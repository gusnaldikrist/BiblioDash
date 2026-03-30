"""
BiblioDash — Parser Layer (1a)

Tanggung jawab: parse file .bib menjadi list[BibEntry].
Tidak tahu apa-apa tentang HTTP, kalkulasi, atau Excel.

Normalisasi:
  - Keywords : split koma atau semicolon, trim, lowercase
  - Authors  : "LastName, FirstName" → "FirstName LastName"
  - Year     : string → int, None jika tidak valid atau tidak ada
  - Journal  : trim whitespace saja, pertahankan case original
  - Entri tanpa keyword/author/year tetap diproses, field diisi default

Kompatibilitas: Python 3.9+
Import: absolute (bukan relative) agar kompatibel dengan Vercel serverless
        yang menjalankan api/index.py sebagai entry point tanpa package context.
"""

from __future__ import annotations

import re
from typing import List, Optional

import bibtexparser
from bibtexparser.bparser import BibTexParser
from bibtexparser.customization import convert_to_unicode

# Absolute imports — aman untuk Vercel serverless dan script langsung
try:
    # Dijalankan sebagai package (python -m, pytest, dll)
    from api.exceptions import BibParseError, EmptyDataError
    from api.models import BibEntry
except ImportError:
    # Dijalankan langsung (vercel dev menjalankan api/index.py secara direct)
    from exceptions import BibParseError, EmptyDataError
    from models import BibEntry


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def parse_bib(file_content: bytes) -> List[BibEntry]:
    """Parse konten raw file .bib → list BibEntry yang sudah dinormalisasi.

    Args:
        file_content: bytes dari file .bib yang diupload.

    Returns:
        List BibEntry, minimal 1 elemen.

    Raises:
        BibParseError : konten tidak bisa diparsing sama sekali.
        EmptyDataError: parsing berhasil tapi tidak ada entri apapun.
    """
    text = _decode(file_content)
    raw_db = _parse_text(text)

    # bibtexparser tidak raise exception untuk malformed file,
    # hanya skip entri yang rusak. Cek manual apakah ada entri.
    if not raw_db.entries:
        # Bedakan: file kosong vs file ada konten tapi semua entri rusak
        if _has_bib_markers(text):
            raise BibParseError(
                "File .bib mengandung entri tapi formatnya tidak valid. "
                "Pastikan setiap entri memiliki tipe (@article, @inproceedings, dll) "
                "dan kurung kurawal yang seimbang."
            )
        raise EmptyDataError(
            "File .bib tidak mengandung entri. Pastikan file berisi data referensi."
        )

    return [_convert_entry(e) for e in raw_db.entries]


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _decode(content: bytes) -> str:
    """Decode bytes ke string, coba UTF-8 lalu latin-1 sebagai fallback."""
    try:
        return content.decode("utf-8")
    except UnicodeDecodeError:
        return content.decode("latin-1")


def _parse_text(text: str):
    """Jalankan bibtexparser. Tidak raise untuk malformed — cek entries setelahnya."""
    try:
        parser = BibTexParser(common_strings=True)
        parser.customization = convert_to_unicode
        parser.ignore_nonstandard_types = False
        db = bibtexparser.loads(text, parser=parser)
        return db
    except Exception as exc:
        raise BibParseError(
            f"File .bib tidak bisa dibaca: {exc}"
        ) from exc


def _has_bib_markers(text: str) -> bool:
    """Cek apakah teks mengandung marker BibTeX (@ diikuti kata)."""
    return bool(re.search(r"@\w+\s*\{", text))


def _convert_entry(raw: dict) -> BibEntry:
    """Konversi satu raw entry dict dari bibtexparser → BibEntry."""
    return BibEntry(
        entry_id=raw.get("ID", ""),
        title=raw.get("title", "").strip(),
        authors=_parse_authors(raw.get("author", "")),
        keywords=_parse_keywords(raw.get("keywords", "")),
        journal=_parse_journal(raw),
        year=_parse_year(raw.get("year", "")),
    )


def _parse_keywords(raw: str) -> List[str]:
    """Split koma atau semicolon, trim, lowercase.

    Mendukung dua format separator yang umum di file .bib:
      - Koma    : keywords = {Machine Learning, Deep Learning}
      - Semicolon: keywords = {Machine Learning; Deep Learning}

    Contoh: "Machine Learning; Deep Learning, NLP"
         → ["machine learning", "deep learning", "nlp"]
    """
    if not raw or not raw.strip():
        return []
    # Normalize: ganti semicolon dengan koma, lalu split
    normalized = raw.replace(";", ",")
    parts = normalized.split(",")
    return [p.strip().lower() for p in parts if p.strip()]


def _parse_authors(raw: str) -> List[str]:
    """Parse field author BibTeX yang dipisah ' and '.

    Format tiap author: "LastName, FirstName" → "FirstName LastName"
    Nama tunggal tanpa koma (e.g. "Organization") → tetap apa adanya.

    Contoh:
        "Smith, John and Doe, Jane" → ["John Smith", "Jane Doe"]
        "Madonna"                   → ["Madonna"]
    """
    if not raw or not raw.strip():
        return []
    # bibtexparser pisahkan authors dengan ' and '
    parts = raw.split(" and ")
    return [_format_author_name(p.strip()) for p in parts if p.strip()]


def _format_author_name(raw: str) -> str:
    """'LastName, FirstName MiddleName' → 'FirstName MiddleName LastName'."""
    if "," not in raw:
        return raw.strip()
    last, _, first = raw.partition(",")
    first = first.strip()
    last = last.strip()
    if first:
        return f"{first} {last}"
    return last


def _parse_year(raw: str) -> Optional[int]:
    """Konversi string tahun ke int, return None jika tidak valid."""
    if not raw:
        return None
    try:
        year = int(str(raw).strip())
        # Sanity check: tahun harus masuk akal
        if 1000 <= year <= 2100:
            return year
        return None
    except (ValueError, TypeError):
        return None


def _parse_journal(raw: dict) -> str:
    """Ambil nama jurnal — coba field 'journal', lalu 'booktitle', lalu 'publisher'."""
    for field_name in ("journal", "booktitle", "publisher"):
        value = raw.get(field_name, "").strip()
        if value:
            return value
    return ""
