# BiblioSheet Frontend UI/UX Design System

## 1. Design Direction

### Purpose
Interface upload file `.bib` → preview hasil analisis → download `.xlsx`. Target pengguna: **peneliti & pustakawan** yang menginginkan alur kerja yang cepat, tanpa hambatan, dan sangat intuitif.

### Tone: Bright, Friendly & Accessible (Light Mode Focus)
Desain yang terasa ringan, menyambut (*welcoming*), dan mengurangi beban kognitif. Berfokus pada kemudahan penggunaan (*ease of function*) dengan antarmuka yang bersih, kontras yang jelas, tingkat keterbacaan (*legibility*) tinggi, dan panduan visual yang ramah.

### Visual Identity

| Token | Nilai |
|---|---|
| **Font Display** | `"Fraunces", serif` — hangat, *approachable*, memiliki aksen organik yang elegan namun santai |
| **Font Body** | `"DM Sans", sans-serif` — geometris yang lembut, sangat bersih, *friendly*, dan optimal untuk data/tabel |
| **Font Mono** | `"Fira Code", monospace` — untuk data numerik yang menuntut presisi |
| **Palet Utama** | Off-White Background `#F8FAFC` (Slate 50), Text Primary `#0F172A` (Slate 900) |
| **Accent Primary** | Cerulean Blue `#0284C7` — menenangkan, tepercaya, kuat sebagai penanda elemen interaktif |
| **Accent Secondary**| Soft Coral `#F43F5E` — untuk highlight yang mengundang perhatian tanpa terkesan agresif |
| **Success / Action**| Fresh Emerald `#10B981` — sebagai indikator aksi selesai (upload sukses) |
| **Surface** | Solid White `#FFFFFF` — dengan *soft drop-shadow* untuk menciptakan elevasi natural yang membedakan kedalaman visual |
| **Border / Line** | Muted Slate `#E2E8F0` — *divider* ruang yang memisahkan area antarmuka dengan sangat subtil |

### Diferensiasi & UX Principles
- **Satu langkah yang tegas** — Fokus kognitif pengguna hanya dipandu untuk satu interaksi utama (Upload). Tombol berukuran solid dengan *touch target* minimal 44x44px.
- **Pendekatan kata yang manusiawi (Micro-copy)** — Hindari frasa mekanis. Lebih baik gunakan "Tarik file .bib Anda ke sini" dan "Memproses hasil analisis..."
- **Light mode by default** — Membaca grid data dan tabel dalam durasi lama akan jauh lebih nyaman dengan skema terang (teks gelap di atas kanvas putih lembut).
- **Feedback interaksi yang mulus** — Dilengkapi penanda *cursor pointer*, indikator *hover* yang sedikit mengangkat elemen UI, serta penanda *focus ring* yang jelas saat ditelusuri via navigasi *keyboard*.

---

## 2. Arsitektur Frontend

```mermaid
graph TD
    subgraph "Single Page App"
        A[App Component]
        A --> B[UploadZone]
        A --> C[ResultPreview]
        A --> D[DownloadButton]
    end

    subgraph "State Variables (useState)"
        E[file: File | null]
        F[status: idle | uploading | done | error]
        G[previewData: object | null]
        H[xlsxBlob: Blob | null]
    end

    B -- "onDrop / onChange" --> E
    E -- "trigger upload" --> F
    F -- "success" --> G
    F -- "success" --> H
    G --> C
    H --> D
```

### Kenapa Tanpa Framework State Management Eksternal?
Struktur direkatkan dengan prinsip **Kemudahan Fungsi & KISS** (*Keep It Simple, Stupid*):
- Cukup dengan 4 variabel *state* esensial di level root `App`.
- Mempertahankan alur aplikasi yang sepenuhnya linear.

---

## 3. Komponen Utama

### 3.1 `<App />` — Root Orchestrator
```
Tanggung jawab:
- Menyimpan semua state esensial aplikasi.
- Berperan sebagai Layout manager dengan memastikan pemanfaatan *negative space* yang lega.
```

### 3.2 `<UploadZone />` — File Upload
```
Props: onFileSelect, status, disabled

Penekanan UX Ramah (Ease of Function):
- Area drop berukuran sangat besar dengan border *dashed* yang membulat empuk (rounded-2xl).
- Visual feedback interaksi seketika:
  - Idle: Abu-abu sangat pudar.
  - Drag-over: Background aktif (biru muda) + border biru solid bergaya *glow*.
  - Done: Transisi warna menjadi lapisan *Emerald* tipis menenangkan penanda sukses.
```

### 3.3 `<ResultPreview />` — Tabel Preview
```
Props: data, activeSheet

Penekanan UX Ramah:
- Tabulasi modern yang memiliki ukuran tap optimal untuk layar sentuh, gaya penulisan Title Case (Bukan ALL CAPS).
- Card Container berwarna putih `#FFFFFF` solid di atas latar belakang Slate 50.
- Lebar tabel maksimal dengan respon warna per-baris (hover-effect halus) agar penyisiran kolom horizontal terasa stabil dan mudah.
```

### 3.4 `<DownloadButton />` — Download .xlsx
```
Props: blob, disabled

Penekanan UX Ramah:
- Tombol tebal ber-elevasi, berada di akhir pembacaan layar, lengkap dengan ikon download tebal (stroke-2).
- Status interaksi menonjol: abu-abu samar pudar ketika proses belum selesai (*disabled*).
```

---

## 4. Data Flow & Custom Hook: `useAnalyze()`

Sama seperti logika terpusat pada file sebelumnya, seluruh fungsionalitas fetch dan ekstraksi data Blob diserahkan kepada fungsi murni (`useAnalyze`) untuk menjaga kebersihan lapisan visual UI (View). Pembacaan XLSX tetap menggunakan dependensi `xlsx` pada sesi peramban klien.

---

## 5. Layout & Responsiveness

### Ruang & Kelonggaran Visual (Spacing Utama)
Keseluruhan antarmuka menonjolkan kolom terpusat `max-w-5xl` yang dibalut jarak bantalan empuk (*padding*) di sisi kanan-kiri.

```
┌────────────────────────────────────────────────────────┐
│                                                        │
│                    [BiblioDash]                        │
│      "Ubah data publikasi menjadi wawasan jelas"       │
│                                                        │
├────────────────────────────────────────────────────────┤
│             ╭────────────────────────────╮             │
│             │                            │             │
│             │       Upload Zone          │             │
│             │   (Bulat & Empuk Dilihat)  │             │
│             │                            │             │
│             ╰────────────────────────────╯             │
├────────────────────────────────────────────────────────┤
│  ╭──────────────────────────────────────────────────╮  │
│  │ [Summary]  [Keywords]  [Authors]  (Tabs modern)  │  │
│  ├──────────────────────────────────────────────────┤  │
│  │ Tabel rapi dominasi latar putih dengan pembatas  │  │
│  │ transparan terang minimalis. Teks renggang (1.6) │  │
│  ╰──────────────────────────────────────────────────╯  │
├────────────────────────────────────────────────────────┤
│             [ ⬇ Unduh Hasil Excel ]                    │
└────────────────────────────────────────────────────────┘
```

---

## 6. CSS Design Tokens (Sistem Tema Terang Ramah)

```css
:root {
  /* Primitive colors */
  --color-slate-50: #F8FAFC;
  --color-slate-100: #F1F5F9;
  --color-slate-200: #E2E8F0;
  --color-slate-600: #475569;
  --color-slate-900: #0F172A;

  --color-blue-50: #EFF6FF;
  --color-blue-500: #0EA5E9;
  --color-blue-600: #0284C7;
  
  --color-emerald-50: #ECFDF5;
  --color-emerald-500: #10B981;

  --color-coral-500: #F43F5E;

  /* Semantic */
  --bg-app: var(--color-slate-50);
  --bg-surface: #FFFFFF;
  --text-primary: var(--color-slate-900);
  --text-secondary: var(--color-slate-600);
  --border-subtle: var(--color-slate-200);

  /* Semantic Action */
  --accent-main: var(--color-blue-600);
  --accent-hover: var(--color-blue-500);
  --success-main: var(--color-emerald-500);
  
  /* Layout & Metrics */
  --font-display: "Fraunces", serif;
  --font-body: "DM Sans", sans-serif;
  --font-mono: "Fira Code", monospace;
  
  --shadow-soft: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
  --radius-card: 1rem;       /* 16px - Membulat, modern, ramah */
  --radius-button: 0.75rem;  /* 12px */
  
  --transition-smooth: 200ms cubic-bezier(0.4, 0, 0.2, 1);
}
```

---

## 7. Animasi Interaksi Terfokus (High Impact, Soft Feel)

- **Hover Button**: Efek kecil translasi naik (`transform: translateY(-2px)`) saat di-hover, mendorong interaksi dengan sangat natural.
- **Memuat Hasil**: Tabulasi & kontainer preview hasil tabel tidak tiba-tiba muncul kasar, tapi dikendalikan transisi `fade-in` beserta modifikasi kedalaman (`scale 0.98 -> 1.00`).
- **Spinner Indikasi**: Komunikasi *loading* transenden tanpa hambatan halaman mengunci total kursor.

---

## 8. Accessibility & UX Checklist (Pro-Max Standards)

Sesuai kualifikasi *ui-ux-pro-max* standar aksesibilitas tinggi:
- [ ] **Color Contrast**: Rasio keterbacaan aman di atas **4.5:1** (teks `--color-slate-600` untuk body sudah memenuhi ambang batas aman di putih).
- [ ] **Touch Targets Aman**: Menyediakan tap area berjarak **44x44px minimal** untuk seluruh komponen yang bisa disentuh/diklik (terutama di peramban *mobile*).
- [ ] **Focus States Visual**: Pengguna *tab navigation* keyboard mendapati blok-blok navigasi memiliki *ring biru jernih* tebal sebagai fokus.
- [ ] **Cursor Khusus Aksi (Pointer)**: Semua entitas beraksi (klik & ketik) didampingi properti CSS `cursor: pointer`.
- [ ] **Akurasi Form Error**: Memiliki instruksi merah koral (`Soft Coral`) ramah (*bukan galak*) yang diletakkan sedekat mungkin persis tempat terjadinya kesalahan.
- [ ] **Tipografi Skalabilitas**: Laman memiliki dasar teks reguler (**minimal 16px** standar untuk versi mobile maupun tampilan desktop).

---

## 9. Dependencies Frontend Tersinkronisasi

Teknologi modern untuk interaksi halus dan ramah tanpa mengorbankan kecepatan:
- `next` / `react` / `react-dom` — Konstruksi fungsional *state-driven*.
- `xlsx` (SheetJS) — Membaca format tabular instan di memori RAM praramban (*browser*).
- `lucide-react` — Ikon garis (stroke) presisi *friendly*, stabil dalam berbagai ukuran layar dengan garis bentuk lembut.
