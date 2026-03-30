# BiblioDash — Sistem Analisis Bibliometrik

## Deskripsi

Sistem bibliometrik yang bertujuan memudahkan peneliti mengekspor metadata penelitian (file `.bib` / BibTeX) menjadi tabel Excel/Spreadsheet. Sistem ini mengisi kekosongan VOSviewer yang hanya menampilkan visualisasi tanpa memberikan data tabel yang bisa digunakan langsung.

## Arsitektur

- **Frontend**: React/Next.js — di-host di Vercel (gratis, tanpa CC)
- **Backend**: Python + Flask (Serverless Functions di Vercel)
- **Input**: File `.bib` (BibTeX) dari Mendeley/Zotero/database akademik
- **Output**: File `.xlsx` (Excel) multi-sheet

### Batasan Vercel Free Tier
| Batasan | Nilai |
|---|---|
| Execution timeout | 10 detik |
| Request body size | 4.5 MB |
| Deployment size | 250 MB |
| Memory | 1024 MB |

### Dependencies Python
- `flask` — web framework
- `bibtexparser` — parsing file .bib
- `pandas` — manipulasi data & co-occurrence matrix
- `openpyxl` — generate file .xlsx
- `networkx` — kalkulasi link strength & network metrics

### Dependencies Frontend
- `next` + `react` + `react-dom` — framework & UI
- `xlsx` (SheetJS) — parse file .xlsx di browser untuk preview tabel (~200KB)

## Fitur (7 Output)

### Sheet 1: Summary Dataset
| Metrik | Deskripsi |
|---|---|
| Total Artikel | Jumlah entri dalam file .bib |
| Total Author Unik | Jumlah author berbeda |
| Total Keyword Unik | Jumlah keyword berbeda |
| Total Jurnal Unik | Jumlah jurnal berbeda |
| Rentang Tahun | Tahun awal – tahun akhir |
| Rata-rata Author/Artikel | Mean jumlah author per entri |
| Rata-rata Keyword/Artikel | Mean jumlah keyword per entri |

### Sheet 2: Tabel Kata Kunci
| Kolom | Deskripsi |
|---|---|
| No | Nomor urut |
| Kata Kunci | Nama keyword (lowercase, normalized) |
| Frekuensi | Jumlah artikel yang mengandung keyword ini |
| Link | Jumlah keyword unik lain yang co-occur |
| Total Link Strength | Total bobot koneksi co-occurrence |
| Tahun (Median) | Median tahun publikasi artikel yang mengandung keyword |
| Tahun Pertama | Tahun pertama keyword muncul |
| Tahun Terakhir | Tahun terakhir keyword muncul |

### Sheet 3: Co-occurrence Kata Kunci
| Kolom | Deskripsi |
|---|---|
| No | Nomor urut |
| Kata Kunci 1 – Kata Kunci 2 | Pasangan keyword dalam satu artikel |
| Total Link Strength | Jumlah artikel di mana keduanya muncul bersamaan |

### Sheet 4: Tabel Author
| Kolom | Deskripsi |
|---|---|
| No | Nomor urut |
| Nama Author | Format: "FirstName LastName" (tidak dibalik) |
| Frekuensi | Jumlah artikel yang ditulis |
| Link | Jumlah co-author unik |
| Total Link Strength | Total koneksi co-authorship |

### Sheet 5: Co-authorship
| Kolom | Deskripsi |
|---|---|
| No | Nomor urut |
| Author 1 – Author 2 | Pasangan author dalam satu artikel |
| Total Link Strength | Jumlah artikel kolaborasi bersama |

### Sheet 6: Tabel Jurnal
| Kolom | Deskripsi |
|---|---|
| No | Nomor urut |
| Nama Jurnal | Nama jurnal/sumber publikasi |
| Frekuensi | Jumlah artikel di jurnal tersebut |

### Sheet 7: Publikasi per Tahun
| Kolom | Deskripsi |
|---|---|
| No | Nomor urut |
| Tahun | Tahun publikasi |
| Jumlah Publikasi | Jumlah artikel pada tahun tersebut |

## Catatan Teknis

- **Keyword parsing**: Split field `keywords` berdasarkan koma, trim whitespace, normalize ke lowercase
- **Author name**: `"LastName, FirstName"` → `"FirstName LastName"`. Nama tunggal tanpa koma tetap apa adanya
- **Co-occurrence**: Artikel dengan keyword A, B, C → pasangan A-B, A-C, B-C (masing-masing +1 link strength)
- **Co-authorship**: Artikel dengan author X, Y, Z → pasangan X-Y, X-Z, Y-Z (masing-masing +1 link strength)

## Tahapan Pengerjaan

### Tahap 1: Backend (Python + Flask)
- [x] 1a. Parser .bib → extract keywords, authors, journals, years
- [x] 1b. Engine kalkulasi (co-occurrence matrix, link strength, summary)
- [x] 1c. Generator .xlsx multi-sheet (openpyxl)
- [x] 1d. Flask API endpoint (upload .bib → download .xlsx)
- [x] 1e. Validasi: test dengan tpbis.bib, bandingkan output dengan VOSviewer

### Tahap 2: Frontend (React/Next.js)
- [x] 2a. Halaman upload file .bib
- [x] 2b. Preview hasil dalam bentuk tabel di browser
- [x] 2c. Tombol download .xlsx

### Tahap 3: Deployment & Polish
- [ ] 3a. Konfigurasi vercel.json (hanya rewrite `/api/*` → Flask, frontend otomatis oleh Vercel)
- [ ] 3b. Deploy ke Vercel
- [ ] 3c. Testing end-to-end

## Struktur Project

```
BiblioDash/
├── api/
│   ├── index.py              ← Flask entry point (API Layer)
│   ├── parser.py             ← BibTeX parser
│   ├── engine.py             ← Kalkulasi bibliometrik
│   ├── generator.py          ← Excel generator
│   └── exceptions.py         ← Custom exceptions
├── src/
│   ├── app/
│   │   ├── layout.tsx        ← Root layout, fonts, metadata
│   │   ├── page.tsx          ← Single page (App component)
│   │   └── globals.css       ← Design tokens + global styles
│   ├── components/
│   │   ├── UploadZone.tsx    ← File upload (drag & drop)
│   │   ├── ResultPreview.tsx ← Tab + tabel preview
│   │   ├── DownloadButton.tsx← Download .xlsx
│   │   └── ErrorMessage.tsx  ← Error display + retry
│   ├── hooks/
│   │   └── useAnalyze.ts     ← Upload + parsing logic
│   ├── lib/
│   │   └── parseXlsx.ts      ← Parse XLSX blob untuk preview
│   └── types/
│       └── index.ts          ← TypeScript interfaces
├── public/
├── requirements.txt          ← Python dependencies
├── package.json              ← Frontend dependencies
├── vercel.json               ← Routing backend only (/api/* → Flask)
└── biblioPlan.md             ← Dokumen ini
```

## Local Development

Gunakan `vercel dev` untuk menjalankan frontend + backend secara bersamaan di lokal:

```bash
# Install Vercel CLI (jika belum)
npm i -g vercel

# Jalankan dev server (handles both Next.js + Python serverless)
vercel dev
```

> **Catatan**: `vercel dev` otomatis menjalankan Next.js dev server dan Python serverless function dalam satu proses. Tidak perlu CORS karena same-origin (`localhost:3000`).