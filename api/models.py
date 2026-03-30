"""
BiblioDash — Data Models (Internal)

Pure Python dataclasses — tidak ada dependency eksternal.
Satu modul khusus models agar bisa di-import oleh semua layer
tanpa menciptakan circular dependency.

Catatan kompatibilitas: menggunakan `from __future__ import annotations`
dan `typing` agar kompatibel dengan Python 3.9+.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


# ---------------------------------------------------------------------------
# Parser output
# ---------------------------------------------------------------------------

@dataclass
class BibEntry:
    """Satu entri artikel dari file .bib, sudah dinormalisasi."""
    entry_id: str                   # ID entri BibTeX (e.g. "smith2020")
    title: str                      # Judul artikel
    authors: List[str]              # ["FirstName LastName", ...]
    keywords: List[str]             # ["keyword1", "keyword2", ...] (lowercase)
    journal: str                    # Nama jurnal/sumber
    year: Optional[int]             # Tahun publikasi, None jika tidak tersedia


# ---------------------------------------------------------------------------
# Engine output — row per sheet
# ---------------------------------------------------------------------------

@dataclass
class SummaryData:
    total_articles: int
    total_unique_authors: int
    total_unique_keywords: int
    total_unique_journals: int
    year_range: str                         # "2018 – 2024" atau "N/A"
    avg_authors_per_article: float
    avg_keywords_per_article: float


@dataclass
class KeywordRow:
    keyword: str
    frequency: int
    link: int                               # jumlah keyword unik yang co-occur
    total_link_strength: int                # total bobot co-occurrence
    year_median: Optional[int]
    year_first: Optional[int]
    year_last: Optional[int]


@dataclass
class CooccurrenceRow:
    keyword_1: str
    keyword_2: str
    total_link_strength: int                # jumlah artikel di mana keduanya muncul


@dataclass
class AuthorRow:
    name: str
    frequency: int
    link: int                               # jumlah co-author unik
    total_link_strength: int                # total bobot co-authorship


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


@dataclass
class AnalysisResult:
    """Hasil lengkap analisis bibliometrik — semua 7 sheet."""
    summary: SummaryData
    keywords: List[KeywordRow]                  = field(default_factory=list)
    keyword_cooccurrence: List[CooccurrenceRow] = field(default_factory=list)
    authors: List[AuthorRow]                    = field(default_factory=list)
    author_coauthorship: List[CoauthorshipRow]  = field(default_factory=list)
    journals: List[JournalRow]                  = field(default_factory=list)
    publications_per_year: List[YearRow]        = field(default_factory=list)
