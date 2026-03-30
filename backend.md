# BiblioDash — Backend Design Document

## 1. Arsitektur Overview

```mermaid
graph TD
    subgraph "Client (Browser)"
        A[Frontend React/Next.js]
    end

    subgraph "Vercel Serverless"
        B[Flask API Endpoint]
        B --> C[Parser Layer]
        C --> D[Engine Layer]
        D --> E[Generator Layer]
    end

    A -- "POST /api/analyze\n(multipart .bib file)" --> B
    E -- "Response\n(.xlsx binary)" --> A
```

### Pola Arsitektur: Layered Architecture (Simplified Clean Architecture)

Mengadopsi prinsip **Clean Architecture** yang disederhanakan sesuai skala project:

| Layer | Tanggung Jawab | Dependency |
|---|---|---|
| **API Layer** | HTTP handling, validasi request, error response | Flask |
| **Parser Layer** | Parsing file `.bib` → data structure internal | bibtexparser |
| **Engine Layer** | Kalkulasi bibliometrik (co-occurrence, link strength) | pandas, networkx |
| **Generator Layer** | Konversi hasil kalkulasi → file `.xlsx` | openpyxl |

**Aliran dependency hanya satu arah**: API → Parser → Engine → Generator

---

## 2. API Design

### Endpoint

```
POST /api/analyze
```

### Request

| Parameter | Tipe | Deskripsi |
|---|---|---|
| `file` | `multipart/form-data` | File `.bib` yang diupload |

**Validasi Request:**
- File wajib ada (`400` jika tidak)
- Ekstensi harus `.bib` (`400` jika bukan)
- Ukuran file ≤ 4 MB (`413` jika melebihi, menyisakan buffer dari limit 4.5 MB Vercel)

### Response

**Sukses (200):**
```
Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
Content-Disposition: attachment; filename="bibliodash_result.xlsx"
```
Body: binary `.xlsx` file

**Error Responses:**

| Status Code | Kondisi | Body |
|---|---|---|
| `400` | File tidak ada / bukan `.bib` / `.bib` kosong / parsing gagal | `{"error": "...", "message": "..."}` |
| `413` | File terlalu besar (> 4 MB) | `{"error": "FileTooLarge", "message": "..."}` |
| `500` | Error tidak terduga di server | `{"error": "InternalError", "message": "..."}` |

**Format Error Response (JSON):**

```json
{
  "error": "InvalidFile",
  "message": "File yang diupload bukan format .bib yang valid"
}
```

### CORS (Opsional)

> **Di production Vercel**: CORS **tidak diperlukan** karena frontend dan backend berada di satu domain (same-origin). `vercel.json` rewrite memastikan `/api/*` diproses oleh Flask tanpa cross-origin request.

> **Di local development**: Juga tidak perlu jika menggunakan `vercel dev` (same-origin `localhost:3000`). Hanya diperlukan jika menjalankan Next.js dan Flask di port terpisah.

Jika diperlukan (dev dengan port terpisah):

```python
Access-Control-Allow-Origin: *
Access-Control-Allow-Methods: POST, OPTIONS
Access-Control-Allow-Headers: Content-Type
```

---

## 3. Data Model Internal

### 3.1 Parsed Entry (Output Parser)

```python
@dataclass
class BibEntry:
    """Satu entri artikel dari file .bib."""
    entry_id: str              # ID entri BibTeX (e.g., "smith2020")
    title: str                 # Judul artikel
    authors: list[str]         # ["FirstName LastName", ...]
    keywords: list[str]        # ["keyword1", "keyword2", ...] (lowercase)
    journal: str               # Nama jurnal
    year: int | None           # Tahun publikasi
```

### 3.2 Analysis Result (Output Engine)

```python
@dataclass
class AnalysisResult:
    """Hasil lengkap analisis bibliometrik."""
    summary: SummaryData
    keywords: list[KeywordRow]
    keyword_cooccurrence: list[CooccurrenceRow]
    authors: list[AuthorRow]
    author_coauthorship: list[CoauthorshipRow]
    journals: list[JournalRow]
    publications_per_year: list[YearRow]
```

**Detail tiap row:**

```python
@dataclass
class SummaryData:
    total_articles: int
    total_unique_authors: int
    total_unique_keywords: int
    total_unique_journals: int
    year_range: str             # "2018 – 2024"
    avg_authors_per_article: float
    avg_keywords_per_article: float

@dataclass
class KeywordRow:
    keyword: str
    frequency: int
    link: int                   # jumlah keyword unik yang co-occur
    total_link_strength: int    # total bobot co-occurrence
    year_median: int
    year_first: int
    year_last: int

@dataclass
class CooccurrenceRow:
    keyword_1: str
    keyword_2: str
    total_link_strength: int    # jumlah artikel keduanya muncul bersama

@dataclass
class AuthorRow:
    name: str
    frequency: int
    link: int                   # jumlah co-author unik
    total_link_strength: int    # total bobot co-authorship

@dataclass
class CoauthorshipRow:
    author_1: str
    author_2: str
    total_link_strength: int

@dataclass
class JournalRow:
    name: str
    frequency: int

@dataclass
class YearRow:
    year: int
    count: int
```

### 3.3 Custom Exceptions

Setiap layer memiliki exception sendiri agar error handling eksplisit dan terpisah dari HTTP concerns:

```python
# exceptions.py — Shared exception definitions

class BiblioDashError(Exception):
    """Base exception untuk BiblioDash."""
    pass

class FileValidationError(BiblioDashError):
    """File tidak ada, ekstensi salah, atau terlalu besar."""
    pass

class BibParseError(BiblioDashError):
    """File .bib tidak bisa diparsing (format rusak/invalid)."""
    pass

class EmptyDataError(BiblioDashError):
    """File .bib valid tapi tidak mengandung entri apapun."""
    pass
```

**Prinsip**: Parser/Engine **raise** exception, API layer **catch & convert** ke HTTP response. Ini memisahkan business logic dari HTTP concerns (SRP).

---

## 4. Struktur File Backend

```
api/
├── index.py                  ← Flask entry point (API Layer)
├── parser.py                 ← BibTeX parser (Parser Layer)
├── engine.py                 ← Kalkulasi bibliometrik (Engine Layer)
├── generator.py              ← Excel generator (Generator Layer)
└── exceptions.py             ← Custom exception classes
```

Satu file per layer + shared exceptions = **mudah dibaca, mudah ditest, dependency jelas**.

---

## 5. Detail Implementasi Per Layer

### 5.1 API Layer (`api/index.py`)

```python
# Pseudocode struktur
from flask import Flask, request, send_file, jsonify
from parser import parse_bib
from engine import analyze
from generator import generate_xlsx
from exceptions import FileValidationError, BibParseError, EmptyDataError

app = Flask(__name__)

@app.route('/api/analyze', methods=['POST'])
def analyze_bib():
    try:
        # 1. Validasi: file ada? ekstensi .bib? ukuran ≤ 4MB?
        file = _validate_upload(request)    # raise FileValidationError

        # 2. Parse file .bib
        entries = parse_bib(file.read())     # raise BibParseError, EmptyDataError

        # 3. Jalankan engine analisis
        result = analyze(entries)

        # 4. Generate & return .xlsx
        xlsx_buffer = generate_xlsx(result)
        return send_file(xlsx_buffer, ...)

    except FileValidationError as e:
        return error_response("ValidationError", str(e), 400)
    except BibParseError as e:
        return error_response("ParseError", str(e), 400)
    except EmptyDataError as e:
        return error_response("EmptyFile", str(e), 400)
    except Exception as e:
        return error_response("InternalError", "Terjadi kesalahan server", 500)
```

**Tanggung jawab:**
- Menerima multipart upload
- Validasi input (file existence, extension, size)
- Orkestrasi pipeline: parse → analyze → generate
- **Catch custom exceptions → convert ke HTTP response** (SRP)
- CORS headers

### 5.2 Parser Layer (`api/parser.py`)

```python
# Pseudocode struktur
def parse_bib(file_content: str) -> list[BibEntry]:
    """Parse konten .bib menjadi list of BibEntry."""
    # 1. Parse dengan bibtexparser
    # 2. Untuk setiap entri:
    #    a. Extract & normalize keywords (split koma, lowercase, trim)
    #    b. Extract & format authors ("Last, First" → "First Last")
    #    c. Extract journal name
    #    d. Extract year (int)
    # 3. Return list[BibEntry]
    pass

def _normalize_keywords(raw: str) -> list[str]:
    """Split, trim, lowercase keywords."""
    pass

def _format_author_name(raw: str) -> str:
    """'LastName, FirstName' → 'FirstName LastName'."""
    pass
```

**Aturan normalisasi:**
- Keywords: `"Machine Learning, deep learning"` → `["machine learning", "deep learning"]`
- Authors: `"Smith, John"` → `"John Smith"` | `"Madonna"` → `"Madonna"`
- Year: string → int, `None` jika tidak valid
- Journal: trim whitespace, biarkan case original
- Entri tanpa keyword/author/year → tetap diproses, field kosong diisi default (`[]`, `""`, `None`)

### 5.3 Engine Layer (`api/engine.py`)

```python
# Pseudocode struktur
def analyze(entries: list[BibEntry]) -> AnalysisResult:
    """Koordinator utama analisis."""
    summary = _build_summary(entries)
    keywords = _analyze_keywords(entries)
    keyword_cooc = _analyze_keyword_cooccurrence(entries)
    authors = _analyze_authors(entries)
    author_coauth = _analyze_author_coauthorship(entries)
    journals = _analyze_journals(entries)
    pub_years = _analyze_publications_per_year(entries)
    
    return AnalysisResult(...)
```

#### Shared Utility: `_calculate_cooccurrence()`

Algoritma co-occurrence keyword dan co-authorship author **identik** (hitung pasangan unik dalam satu artikel). Mengikuti prinsip **DRY** tanpa premature abstraction (sudah 2 kasus identik):

```python
def _calculate_cooccurrence(
    items_per_article: list[list[str]]
) -> Counter:
    """Hitung co-occurrence untuk keyword ATAU author.
    
    Args:
        items_per_article: list of lists, e.g. [["kw1", "kw2"], ["kw1", "kw3"]]
    
    Returns:
        Counter dengan key = tuple(sorted(pair)), value = jumlah co-occurrence
    """
    pair_counts = Counter()
    for items in items_per_article:
        for pair in itertools.combinations(sorted(set(items)), 2):
            pair_counts[pair] += 1
    return pair_counts
```

**Penggunaan:**

```python
# Keyword co-occurrence
keyword_lists = [entry.keywords for entry in entries]
kw_pairs = _calculate_cooccurrence(keyword_lists)

# Author co-authorship (algoritma sama, data berbeda)
author_lists = [entry.authors for entry in entries]
auth_pairs = _calculate_cooccurrence(author_lists)
```

#### Kalkulasi Link & Total Link Strength per item

```python
def _calculate_link_metrics(
    pair_counts: Counter,
    item: str
) -> tuple[int, int]:
    """Hitung link dan total_link_strength untuk satu item."""
    link = 0           # jumlah item unik yang co-occur
    total_strength = 0  # total bobot semua co-occurrence
    for (a, b), count in pair_counts.items():
        if a == item or b == item:
            link += 1
            total_strength += count
    return link, total_strength
```

**Catatan performa:**
- Menggunakan `itertools.combinations()` untuk generate pasangan
- Menggunakan `collections.Counter` untuk akumulasi
- `set(items)` di dalam loop untuk deduplikasi per artikel
- Sorting output by frekuensi (descending)

### 5.4 Generator Layer (`api/generator.py`)

```python
# Pseudocode struktur
def generate_xlsx(result: AnalysisResult) -> BytesIO:
    """Generate Excel file multi-sheet dari AnalysisResult."""
    wb = openpyxl.Workbook()
    
    _write_summary_sheet(wb, result.summary)
    _write_keywords_sheet(wb, result.keywords)
    _write_cooccurrence_sheet(wb, result.keyword_cooccurrence)
    _write_authors_sheet(wb, result.authors)
    _write_coauthorship_sheet(wb, result.author_coauthorship)
    _write_journals_sheet(wb, result.journals)
    _write_years_sheet(wb, result.publications_per_year)
    
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer
```

**Formatting Excel:**
- Header row: **bold**, background color, auto-filter
- Kolom `No`: auto-increment mulai 1
- Lebar kolom: auto-fit berdasarkan konten
- Sheet names: `"Summary"`, `"Keywords"`, `"Keyword Co-occurrence"`, `"Authors"`, `"Co-authorship"`, `"Journals"`, `"Publications per Year"`

---

## 6. Error Handling Strategy

```mermaid
flowchart TD
    A[Request masuk] --> B{File ada?}
    B -- Tidak --> E1[400: NoFile]
    B -- Ya --> C{Ekstensi .bib?}
    C -- Tidak --> E2[400: InvalidExtension]
    C -- Ya --> D{Size ≤ 4MB?}
    D -- Tidak --> E3[413: FileTooLarge]
    D -- Ya --> F[Parse .bib]
    F --> G{Parse berhasil?}
    G -- Tidak --> E4[400: ParseError]
    G -- Ya --> H{Entry > 0?}
    H -- Tidak --> E5[400: EmptyFile]
    H -- Ya --> I[Engine Analyze]
    I --> J[Generate XLSX]
    J --> K[200: Return .xlsx]
```

**Flow exception**: Parser/Engine **raise** custom exception → API layer **catch** → convert ke JSON response.

Semua error dikembalikan dalam format JSON konsisten:

```python
def error_response(error_code: str, message: str, status: int):
    return jsonify({"error": error_code, "message": message}), status
```

**Mapping Exception → HTTP:**

| Exception | HTTP Status | Error Code |
|---|---|---|
| `FileValidationError` | 400 | `ValidationError` |
| `BibParseError` | 400 | `ParseError` |
| `EmptyDataError` | 400 | `EmptyFile` |
| `Exception` (catch-all) | 500 | `InternalError` |

---

## 7. Konfigurasi Deployment

### `requirements.txt`

```
flask==3.1.*
bibtexparser==1.4.*
pandas==2.2.*
openpyxl==3.1.*
networkx==3.4.*
```

### `vercel.json` (backend routing)

```json
{
  "rewrites": [
    { "source": "/api/(.*)", "destination": "/api/index" }
  ]
}
```

---

## 8. Batasan & Mitigasi

| Batasan | Dampak | Mitigasi |
|---|---|---|
| Vercel timeout 10 detik | File `.bib` sangat besar mungkin timeout | Batasi ukuran file (4 MB ≈ ~2000 entri), optimasi kode |
| Memory 1024 MB | Dataset sangat besar | Proses streaming per-entri, hindari duplikasi dataframe |
| Stateless (serverless) | Tidak bisa simpan state | Proses satu kali langsung: upload → proses → download |
| Cold start | Request pertama lambat | Flask ringan, dependencies minimal |

---

## 9. Rencana Testing

### Unit Test (Opsional, manual via script)

| Test Case | Deskripsi |
|---|---|
| `test_parser_keywords` | Keywords di-split koma, lowercase, trim |
| `test_parser_authors` | "Last, First" → "First Last" |
| `test_parser_empty` | File .bib kosong → return `[]` |
| `test_engine_cooccurrence` | 3 keywords → 3 pasangan, masing-masing strength 1 |
| `test_engine_link_count` | Keyword co-occur dengan 2 lain → link = 2 |
| `test_generator_sheets` | Output .xlsx memiliki 7 sheet |

### Validasi Manual

1. Upload `tpbis.bib` → download `.xlsx`
2. Bandingkan frekuensi keyword dengan output VOSviewer
3. Verifikasi jumlah sheet (harus 7)
4. Buka di Excel/Spreadsheet → pastikan format tabel benar

---

## 10. Referensi Prinsip Desain

### Dari API Design Principles
- ✅ **Consistent Error Format**: Semua error return `{"error", "message"}`
- ✅ **HTTP Status Codes**: 200, 400, 413, 500 sesuai semantik
- ✅ **Stateless**: Request mandiri, tidak bergantung state sebelumnya

### Dari Architecture Patterns (Clean Architecture)
- ✅ **Separation of Concerns**: 4 layer terpisah (API, Parser, Engine, Generator)
- ✅ **Dependency satu arah**: API → Parser → Engine → Generator
- ✅ **Testable**: Setiap layer bisa ditest independen

### Dari Design System Patterns
- ✅ **Konsistensi output**: Format Excel terstandar (header bold, auto-filter, numbering)
- ✅ **Naming convention**: Sheet names deskriptif dan konsisten
- ✅ **Semantic structure**: Data model menggunakan dataclass dengan nama field bermakna

### Dari Python Design Patterns
- ✅ **KISS**: Tidak ada factory/registry/decorator pattern yang tidak perlu
- ✅ **Single Responsibility**: 1 file = 1 concern, exception terpisah dari HTTP
- ✅ **Composition over Inheritance**: Tidak ada class hierarchy, hanya dataclass + fungsi
- ✅ **Rule of Three**: `_calculate_cooccurrence()` diabstraksi karena sudah 2 kasus identik
- ✅ **Keep Functions Small**: Fungsi terfokus, max 20-30 baris
- ✅ **Explicit Error Types**: Custom exceptions per layer, bukan string error codes
