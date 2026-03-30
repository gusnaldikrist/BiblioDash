# BiblioDash — Progress Report

> Terakhir diperbarui: 12 Maret 2026

## Cara Menjalankan Lokal

Butuh **2 terminal** bersamaan:

```powershell
# Terminal 1: Flask backend → http://localhost:5000
cd c:\ngoding\BiblioDash
python api/index.py

# Terminal 2: Next.js frontend → http://localhost:3000
cd c:\ngoding\BiblioDash
npm run dev
```

Buka browser ke **http://localhost:3000**

**Stop:** Tekan `Ctrl+C` di masing-masing terminal.

---

## Status Keseluruhan

| Tahap | Deskripsi | Status |
|---|---|---|
| **1 — Backend** | Parser, engine, generator, API, validasi | ✅ Selesai |
| **2 — Frontend** | Upload, preview tabel, download | ✅ Selesai |
| **3 — Deployment** | Vercel config, deploy, E2E testing | ⏳ Belum |

---

## Tahap 1: Backend (Python/Flask)

### 1a — Parser `.bib`
**File:** `api/parser.py`, `api/models.py`, `api/exceptions.py`, `api/__init__.py`, `requirements.txt`

- Parser BibTeX dengan normalisasi field (title, author, keywords, journal, year)
- DataClass `BibEntry` sebagai model data utama
- Custom exceptions: `FileValidationError`, `BibParseError`, `EmptyDataError`
- Handling edge case: entri tanpa keywords, author tunggal, tahun tidak valid

### 1b — Engine Kalkulasi
**File:** `api/engine.py`

Kalkulasi bibliometrik dari `list[BibEntry]` → `AnalysisResult`:
- **Summary**: total artikel/author/keyword/jurnal, rentang tahun, rata-rata author & keyword per artikel
- **Keywords**: frekuensi, jumlah link, total link strength, tahun median/pertama/terakhir
- **Co-occurrence keywords**: pasangan keyword yang co-appear, bobot = jumlah artikel
- **Authors**: frekuensi, jumlah co-author unik, total link strength
- **Co-authorship**: pasangan author yang co-appear
- **Journals**: frekuensi per jurnal
- **Publikasi per Tahun**: count artikel per tahun

### 1c — Generator Excel
**File:** `api/generator.py`

Menghasilkan file `.xlsx` 7 sheet dengan `openpyxl`:
| Sheet | Nama di File |
|---|---|
| Summary | `Summary Dataset` |
| Keywords | `Kata Kunci` |
| Keyword co-occurrence | `Co-occurrence KW` |
| Authors | `Author` |
| Co-authorship | `Co-authorship` |
| Journals | `Jurnal` |
| Yearly trend | `Publikasi per Tahun` |

### 1d — Flask API
**File:** `api/index.py`

- Endpoint `POST /api/analyze` — terima `.bib`, return `.xlsx`
- Endpoint `GET /api/health` — health check untuk monitoring
- Validasi: ekstensi `.bib`, ukuran ≤ 4 MB, file tidak kosong
- CORS headers untuk frontend (dev & production)
- Consistent JSON error format: `{"error": "...", "message": "..."}`

### 1e — Validasi End-to-End
**File:** `fixtures/sample_tpbis.bib`, `test_e2e.py`

- Fixture 14 entri (12 normal + 1 tanpa keywords + 1 author tunggal)
- Test verifikasi: 7 sheet XLSX, 7 metrik Summary, semua data count
- Hasil: **100% passed**

---

## Tahap 2: Frontend (Next.js 15 + TypeScript)

**Stack:** Next.js 15, React 19, TypeScript, styled-jsx (CSS-in-JS)

**Struktur:**
```
src/
├── app/
│   ├── page.tsx          — halaman utama (flow upload → preview → download)
│   ├── layout.tsx        — root layout + metadata SEO
│   └── globals.css       — design tokens & reset CSS
├── components/
│   ├── UploadZone.tsx    — drag-and-drop + click upload
│   ├── ResultPreview.tsx — 7-tab preview tabel dari XLSX
│   ├── DownloadButton.tsx — tombol download dengan nama file dinamis
│   └── ErrorMessage.tsx  — error display dengan retry
├── hooks/
│   └── useAnalyze.ts     — state management seluruh flow (idle/uploading/done/error)
├── lib/
│   └── parseXlsx.ts      — parse XLSX blob → JS object untuk preview
└── types/
    └── index.ts          — TypeScript interfaces + styled-jsx declaration
```

### Komponen Utama

**`UploadZone`** — drag-and-drop file `.bib` dengan:
- Visual feedback saat drag-over
- Validasi ekstensi di sisi client (`.bib` only)
- Loading state saat upload berlangsung

**`ResultPreview`** — tabbed preview 7 sheet:
- `SHEET_MAP` mapping nama tab English → nama sheet Indonesia dari API
- Table dengan sticky header, horizontal scroll
- Accessible: `role="tablist"`, `aria-selected`, `aria-controls`

**`DownloadButton`** — download hasil analisis:
- Nama file dinamis dari nama file asli user: `mytesis.bib` → `mytesis_analysis.xlsx`
- Blob URL lifecycle management (revoke setelah click)

**`useAnalyze` hook** — state machine:
```
idle → uploading → done
              ↘ error
```
- Expose: `fileName`, `status`, `previewData`, `xlsxBlob`, `errorMessage`
- Strict TypeScript: `err: unknown` pattern

---

## Bug & Fix yang Diselesaikan

| # | File | Bug | Fix |
|---|---|---|---|
| 1 | `package.json` | `next: "^16.1.6"` tidak exist | → `^15.3.0` |
| 2 | `ResultPreview.tsx` | Tab selalu kosong (nama sheet mismatch) | Tambah `SHEET_MAP` |
| 3 | `next.config.js` | Tidak ada proxy ke Flask | Tambah `rewrites()` → port 5000 |
| 4 | `useAnalyze.ts` | `file: File` state unused | Ganti → `fileName: string` untuk dynamic download name |
| 5 | `engine.py` | Pylance false-positive pada `round()` | Ganti ke `.__round__(2)` |
| 6 | `test_e2e.py` | Hanya cek 1 metrik Summary, bug print | Full 7 metrik + fix print dinamis |
| 7 | `fixtures/sample_tpbis.bib` | Tidak ada edge case | Tambah entri no-keyword & single-author |

---

## Tahap 3: Deployment (Belum)

- [ ] **3a** Buat `vercel.json` dengan rewrite `/api/*` → Flask serverless
- [ ] **3b** Deploy ke Vercel (frontend otomatis, backend via Python runtime)
- [ ] **3c** Testing end-to-end di URL production
