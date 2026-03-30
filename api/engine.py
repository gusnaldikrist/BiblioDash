"""
BiblioDash — Engine Layer (1b)

Tanggung jawab: menerima list[BibEntry] → menghasilkan AnalysisResult.
Tidak tahu apa-apa tentang HTTP, file I/O, atau Excel.

Kalkulasi yang dilakukan:
  1. Summary    — metrik keseluruhan dataset
  2. Keywords   — frekuensi, link, total link strength, tahun median/pertama/terakhir
  3. Keyword Co-occurrence — pasangan keyword yang muncul bersama, bobot = jumlah artikel
  4. Authors    — frekuensi, link (co-author unik), total link strength
  5. Co-authorship — pasangan author yang muncul bersama, bobot = jumlah artikel
  6. Journals   — frekuensi per jurnal
  7. Publikasi per Tahun — count artikel per tahun

Kompleksitas:
  - Co-occurrence / co-authorship  : O(n * k^2) di mana n = artikel, k = rata-rata items per artikel
  - Heap-sort (sorted output)      : O(m log m) di mana m = jumlah pair unik

Kompatibilitas: Python 3.9+
"""

from __future__ import annotations

import statistics
from collections import Counter, defaultdict
from itertools import combinations
from typing import Dict, List, Optional, Tuple

try:
    from api.models import (  # type: ignore[import-untyped]
        AnalysisResult, AuthorRow, BibEntry, CoauthorshipRow,
        CooccurrenceRow, JournalRow, KeywordRow, SummaryData, YearRow,
    )
except ImportError:
    from models import (  # type: ignore[import-untyped]
        AnalysisResult, AuthorRow, BibEntry, CoauthorshipRow,
        CooccurrenceRow, JournalRow, KeywordRow, SummaryData, YearRow,
    )


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def analyze(entries: List[BibEntry]) -> AnalysisResult:
    """Hitung semua metrik bibliometrik dari daftar BibEntry.

    Args:
        entries: List BibEntry dari parser layer. Minimal 1 elemen.

    Returns:
        AnalysisResult berisi semua data yang akan ditulis ke 7 sheet Excel.
    """
    kw_cooc   = _build_cooccurrence(entries, field="keywords")
    auth_cooc = _build_cooccurrence(entries, field="authors")

    return AnalysisResult(
        summary             = _calc_summary(entries),
        keywords            = _calc_keywords(entries, kw_cooc),
        keyword_cooccurrence= _calc_cooccurrence_rows(kw_cooc),
        authors             = _calc_authors(entries, auth_cooc),
        author_coauthorship = _calc_coauth_rows(auth_cooc),
        journals            = _calc_journals(entries),
        publications_per_year = _calc_per_year(entries),
    )


# ---------------------------------------------------------------------------
# Co-occurrence / co-authorship matrix builder (shared logic)
# ---------------------------------------------------------------------------

def _build_cooccurrence(
    entries: List[BibEntry],
    field: str,          # "keywords" atau "authors"
) -> Dict[Tuple[str, str], int]:
    """Bangun matriks co-occurrence sebagai dict pair → link strength.

    Setiap artikel berkontribusi +1 untuk setiap pasangan unik dari
    daftar field-nya. Pasangan diurutkan secara alfabet agar (A, B) == (B, A).

    Contoh untuk 1 artikel dengan keywords ["ml", "ai", "nlp"]:
        ("ai", "ml") += 1
        ("ai", "nlp") += 1
        ("ml", "nlp") += 1
    """
    matrix: Dict[Tuple[str, str], int] = {}
    for entry in entries:
        items: List[str] = getattr(entry, field)
        unique = list(dict.fromkeys(items))  # deduplicate, pertahankan urutan
        for a, b in combinations(sorted(unique), 2):
            matrix[(a, b)] = matrix.get((a, b), 0) + 1
    return matrix


# ---------------------------------------------------------------------------
# 1. Summary
# ---------------------------------------------------------------------------

def _calc_summary(entries: List[BibEntry]) -> SummaryData:
    all_authors  = [a for e in entries for a in e.authors]
    all_keywords = [k for e in entries for k in e.keywords]
    all_journals = [e.journal for e in entries if e.journal]
    years        = [e.year for e in entries if e.year is not None]

    year_range: str
    if years:
        year_range = f"{min(years)} – {max(years)}"
    else:
        year_range = "N/A"

    n = len(entries)
    avg_authors:  float = (len(all_authors)  / n).__round__(2) if n else 0.0
    avg_keywords: float = (len(all_keywords) / n).__round__(2) if n else 0.0

    return SummaryData(
        total_articles           = n,
        total_unique_authors     = len(set(all_authors)),
        total_unique_keywords    = len(set(all_keywords)),
        total_unique_journals    = len(set(all_journals)),
        year_range               = year_range,
        avg_authors_per_article  = avg_authors,
        avg_keywords_per_article = avg_keywords,
    )


# ---------------------------------------------------------------------------
# 2. Keywords sheet
# ---------------------------------------------------------------------------

def _calc_keywords(
    entries: List[BibEntry],
    kw_cooc: Dict[Tuple[str, str], int],
) -> List[KeywordRow]:
    """Hitung statistik per keyword: frekuensi, link, total link strength, tahun."""

    # Frekuensi keyword
    freq: Counter = Counter(kw for e in entries for kw in e.keywords)

    # Peta keyword → tahun-tahun artikel yang mengandungnya
    kw_years: Dict[str, List[int]] = {}
    for entry in entries:
        if entry.year is not None:
            for kw in entry.keywords:
                kw_years.setdefault(kw, []).append(entry.year)

    # Dari matriks co-occurrence: hitung link (jumlah partner unik) &
    # total link strength (jumlah artikel bersama) per keyword
    link_count:    Dict[str, int] = {}
    link_strength: Dict[str, int] = {}

    for (a, b), strength in kw_cooc.items():
        link_count[a]    = link_count.get(a, 0) + 1
        link_count[b]    = link_count.get(b, 0) + 1
        link_strength[a] = link_strength.get(a, 0) + strength
        link_strength[b] = link_strength.get(b, 0) + strength

    rows: List[KeywordRow] = []
    for kw, count in freq.items():
        kw_year_list = kw_years.get(kw, [])
        rows.append(KeywordRow(
            keyword             = kw,
            frequency           = count,
            link                = link_count.get(kw, 0),
            total_link_strength = link_strength.get(kw, 0),
            year_median         = int(round(statistics.median(kw_year_list))) if kw_year_list else None,
            year_first          = min(kw_year_list) if kw_year_list else None,
            year_last           = max(kw_year_list) if kw_year_list else None,
        ))

    # Sort: frequency desc, lalu keyword asc (tie-breaker)
    rows.sort(key=lambda r: (-r.frequency, r.keyword))
    return rows


# ---------------------------------------------------------------------------
# 3. Keyword Co-occurrence sheet
# ---------------------------------------------------------------------------

def _calc_cooccurrence_rows(
    kw_cooc: Dict[Tuple[str, str], int],
) -> List[CooccurrenceRow]:
    rows = [
        CooccurrenceRow(keyword_1=a, keyword_2=b, total_link_strength=strength)
        for (a, b), strength in kw_cooc.items()
    ]
    # Sort: strength desc, lalu pasangan asc
    rows.sort(key=lambda r: (-r.total_link_strength, r.keyword_1, r.keyword_2))
    return rows


# ---------------------------------------------------------------------------
# 4. Authors sheet
# ---------------------------------------------------------------------------

def _calc_authors(
    entries: List[BibEntry],
    auth_cooc: Dict[Tuple[str, str], int],
) -> List[AuthorRow]:
    freq: Counter = Counter(a for e in entries for a in e.authors)

    link_count:    Dict[str, int] = {}
    link_strength: Dict[str, int] = {}
    for (a, b), strength in auth_cooc.items():
        link_count[a]    = link_count.get(a, 0) + 1
        link_count[b]    = link_count.get(b, 0) + 1
        link_strength[a] = link_strength.get(a, 0) + strength
        link_strength[b] = link_strength.get(b, 0) + strength

    rows = [
        AuthorRow(
            name                = author,
            frequency           = count,
            link                = link_count.get(author, 0),
            total_link_strength = link_strength.get(author, 0),
        )
        for author, count in freq.items()
    ]
    rows.sort(key=lambda r: (-r.frequency, r.name))
    return rows


# ---------------------------------------------------------------------------
# 5. Co-authorship sheet
# ---------------------------------------------------------------------------

def _calc_coauth_rows(
    auth_cooc: Dict[Tuple[str, str], int],
) -> List[CoauthorshipRow]:
    rows = [
        CoauthorshipRow(author_1=a, author_2=b, total_link_strength=strength)
        for (a, b), strength in auth_cooc.items()
    ]
    rows.sort(key=lambda r: (-r.total_link_strength, r.author_1, r.author_2))
    return rows


# ---------------------------------------------------------------------------
# 6. Journals sheet
# ---------------------------------------------------------------------------

def _calc_journals(entries: List[BibEntry]) -> List[JournalRow]:
    freq: Counter = Counter(e.journal for e in entries if e.journal)
    rows = [JournalRow(name=name, frequency=count) for name, count in freq.items()]
    rows.sort(key=lambda r: (-r.frequency, r.name))
    return rows


# ---------------------------------------------------------------------------
# 7. Publications per Year sheet
# ---------------------------------------------------------------------------

def _calc_per_year(entries: List[BibEntry]) -> List[YearRow]:
    freq: Counter = Counter(e.year for e in entries if e.year is not None)
    rows = [YearRow(year=year, count=count) for year, count in freq.items()]
    rows.sort(key=lambda r: r.year)   # sort ascending by year
    return rows
