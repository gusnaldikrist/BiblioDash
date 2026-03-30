# BiblioDash — Catatan Pengembangan

Dokumen ini berisi daftar perbaikan dan fitur yang direncanakan untuk pengembangan BiblioDash ke depan.

---

## 🐛 Perbaikan (Bug Fix & Revisi)

### 1. Revisi Klasifikasi Tipe Dokumen

**Status:** Perlu diperbaiki

Saat ini bagian analisis sumber mengasumsikan semua entri bertipe jurnal (*journal article*). Padahal metadata BibTeX mencakup berbagai tipe dokumen lain, di antaranya:

- `@inproceedings` / `@conference` — prosiding seminar atau konferensi
- `@book` / `@incollection` — buku dan bab buku
- `@thesis` / `@mastersthesis` / `@phdthesis` — skripsi dan tesis
- `@techreport` — laporan teknis
- `@misc` — dokumen tidak terkategorikan

**Rencana:** Analisis distribusi sumber akan dikelompokkan berdasarkan field `ENTRYTYPE` sehingga laporan mencerminkan keragaman tipe dokumen secara akurat.

---

## ✨ Fitur Baru

### 2. Detail Relasi Kata Kunci dan Penulis

**Status:** Direncanakan

Saat ini analisis kata kunci dan penulis hanya menampilkan frekuensi kemunculan. Fitur ini akan menambahkan lapisan informasi berupa **jaringan relasi**, yaitu:

- **Kata kunci:** untuk setiap kata kunci, tampilkan kata kunci lain yang sering muncul bersamaan dalam satu entri, beserta frekuensi ko-kemunculannya (*co-occurrence*).
- **Penulis:** untuk setiap penulis, tampilkan penulis lain yang pernah berkolaborasi, beserta jumlah karya bersama.

Output akan ditambahkan sebagai sheet terpisah di file `.xlsx`, sehingga dapat langsung divisualisasikan di VOSviewer atau Gephi.

---

### 3. Manajemen Metadata dengan Ekspor CSV (Standar Scopus)

**Status:** Dalam perencanaan

Fitur ini memungkinkan pengguna mengelola metadata publikasi secara manual melalui antarmuka web, lalu mengekspornya dalam format CSV yang kompatibel dengan standar Scopus.

**Alur yang direncanakan:**
1. Input data publikasi secara manual melalui form (judul, penulis, tahun, sumber, kata kunci, dll.)
2. Data tersimpan sementara di sesi browser
3. Ekspor ke file `.csv` dengan kolom mengikuti struktur ekspor Scopus

**Kolom CSV mengacu standar Scopus**, antara lain:
`Authors`, `Author full names`, `Author(s) ID`, `Title`, `Year`, `Source title`, `Volume`, `Issue`, `Art. No.`, `Page start`, `Page end`, `Cited by`, `DOI`, `Affiliations`, `Authors with affiliations`, `Abstract`, `Author Keywords`, `Index Keywords`, `Document Type`, `Source`, `EID`

**Tujuan:** hasil ekspor dapat langsung digunakan sebagai input VOSviewer tanpa konversi tambahan.

---

## 📌 Catatan

- Semua fitur di atas bersifat *backward compatible* — tidak mengubah perilaku fitur yang sudah ada.
- Kontribusi dan masukan sangat terbuka. Silakan buka *issue* atau *pull request* di repositori ini.
