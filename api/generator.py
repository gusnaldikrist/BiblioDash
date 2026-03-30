"""
BiblioDash — Generator Layer (1c)

Tanggung jawab: menerima AnalysisResult → menghasilkan file .xlsx in-memory.
Tidak tahu apa-apa tentang HTTP, parsing, atau kalkulasi.

Output: io.BytesIO berisi file .xlsx siap diserahkan ke Flask send_file().

7 Sheet yang dihasilkan:
  1. Summary Dataset     — metrik keseluruhan
  2. Kata Kunci          — per-keyword statistics
  3. Co-occurrence KW    — pasangan keyword
  4. Author              — per-author statistics
  5. Co-authorship       — pasangan author
  6. Jurnal              — frekuensi per jurnal
  7. Publikasi per Tahun — count per year

Styling:
  - Header row  : background biru tua (#1F3864), teks putih, bold, center
  - Kolom "No"  : center-aligned
  - Numerik     : right-aligned
  - Teks        : left-aligned
  - Semua sheet : freeze panes pada baris header, auto column width
  - Tidak ada merge cells (agar mudah diproses VOSviewer / Tableau)

Kompatibilitas: Python 3.9+
"""

from __future__ import annotations

import io
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import (
    Alignment, Border, Font, PatternFill, Side
)
from openpyxl.utils import get_column_letter

try:
    from api.models import (
        AnalysisResult, SummaryData,
        KeywordRow, CooccurrenceRow,
        AuthorRow, CoauthorshipRow,
        JournalRow, YearRow,
    )
except ImportError:
    from models import (  # type: ignore[no-redef]
        AnalysisResult, SummaryData,
        KeywordRow, CooccurrenceRow,
        AuthorRow, CoauthorshipRow,
        JournalRow, YearRow,
    )


# ---------------------------------------------------------------------------
# Konstanta Styling
# ---------------------------------------------------------------------------

_HEADER_FILL   = PatternFill("solid", fgColor="1F3864")  # biru tua
_HEADER_FONT   = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
_BODY_FONT     = Font(name="Calibri", size=11)
_CENTER_ALIGN  = Alignment(horizontal="center", vertical="center", wrap_text=False)
_LEFT_ALIGN    = Alignment(horizontal="left",   vertical="center", wrap_text=False)
_RIGHT_ALIGN   = Alignment(horizontal="right",  vertical="center", wrap_text=False)

_THIN_SIDE     = Side(style="thin", color="D9D9D9")
_CELL_BORDER   = Border(
    left=_THIN_SIDE, right=_THIN_SIDE,
    top=_THIN_SIDE,  bottom=_THIN_SIDE,
)

_ROW_HEIGHT    = 16   # pt
_HEADER_HEIGHT = 20   # pt
_MIN_COL_WIDTH = 10
_MAX_COL_WIDTH = 60
_COL_PADDING   = 4    # karakter extra setelah max content


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def generate_xlsx(result: AnalysisResult) -> io.BytesIO:
    """Generate file .xlsx multi-sheet dari AnalysisResult.

    Args:
        result: AnalysisResult dari engine layer.

    Returns:
        io.BytesIO: buffer berisi file .xlsx siap dikirim via HTTP.
    """
    wb = Workbook()
    wb.remove(wb.active)   # hapus default sheet kosong

    _write_summary(wb, result.summary)
    _write_keywords(wb, result.keywords)
    _write_kw_cooccurrence(wb, result.keyword_cooccurrence)
    _write_authors(wb, result.authors)
    _write_coauthorship(wb, result.author_coauthorship)
    _write_journals(wb, result.journals)
    _write_per_year(wb, result.publications_per_year)

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer


# ---------------------------------------------------------------------------
# Sheet 1: Summary Dataset
# ---------------------------------------------------------------------------

def _write_summary(wb: Workbook, summary: SummaryData) -> None:
    ws = wb.create_sheet("Summary Dataset")

    # Layout: dua kolom — Metrik | Nilai
    headers = ["Metrik", "Nilai"]
    rows: list[tuple[str, Any]] = [
        ("Total Artikel",               summary.total_articles),
        ("Total Author Unik",           summary.total_unique_authors),
        ("Total Keyword Unik",          summary.total_unique_keywords),
        ("Total Jurnal Unik",           summary.total_unique_journals),
        ("Rentang Tahun",               summary.year_range),
        ("Rata-rata Author/Artikel",    summary.avg_authors_per_article),
        ("Rata-rata Keyword/Artikel",   summary.avg_keywords_per_article),
    ]

    _write_header_row(ws, headers)
    for i, (label, value) in enumerate(rows, start=2):
        _write_cell(ws, i, 1, label, _LEFT_ALIGN)
        # Angka rata-rata → tampilkan 2 desimal
        if isinstance(value, float):
            _write_cell(ws, i, 2, round(value, 2), _RIGHT_ALIGN)
        elif isinstance(value, int):
            _write_cell(ws, i, 2, value, _RIGHT_ALIGN)
        else:
            _write_cell(ws, i, 2, value, _LEFT_ALIGN)

    _auto_width(ws)
    _style_body_rows(ws, start_row=2)
    ws.freeze_panes = "A2"


# ---------------------------------------------------------------------------
# Sheet 2: Kata Kunci
# ---------------------------------------------------------------------------

def _write_keywords(wb: Workbook, rows: list[KeywordRow]) -> None:
    ws = wb.create_sheet("Kata Kunci")
    headers = ["No", "Kata Kunci", "Frekuensi", "Link",
               "Total Link Strength", "Tahun (Median)", "Tahun Pertama", "Tahun Terakhir"]
    _write_header_row(ws, headers)

    for i, r in enumerate(rows, start=1):
        row_num = i + 1
        _write_cell(ws, row_num, 1, i,              _CENTER_ALIGN)
        _write_cell(ws, row_num, 2, r.keyword,      _LEFT_ALIGN)
        _write_cell(ws, row_num, 3, r.frequency,    _RIGHT_ALIGN)
        _write_cell(ws, row_num, 4, r.link,         _RIGHT_ALIGN)
        _write_cell(ws, row_num, 5, r.total_link_strength, _RIGHT_ALIGN)
        _write_cell(ws, row_num, 6, r.year_median,  _CENTER_ALIGN)
        _write_cell(ws, row_num, 7, r.year_first,   _CENTER_ALIGN)
        _write_cell(ws, row_num, 8, r.year_last,    _CENTER_ALIGN)

    _auto_width(ws)
    _style_body_rows(ws, start_row=2)
    ws.freeze_panes = "A2"


# ---------------------------------------------------------------------------
# Sheet 3: Co-occurrence Kata Kunci
# ---------------------------------------------------------------------------

def _write_kw_cooccurrence(wb: Workbook, rows: list[CooccurrenceRow]) -> None:
    ws = wb.create_sheet("Co-occurrence KW")
    headers = ["No", "Kata Kunci 1", "Kata Kunci 2", "Total Link Strength"]
    _write_header_row(ws, headers)

    for i, r in enumerate(rows, start=1):
        row_num = i + 1
        _write_cell(ws, row_num, 1, i,                      _CENTER_ALIGN)
        _write_cell(ws, row_num, 2, r.keyword_1,            _LEFT_ALIGN)
        _write_cell(ws, row_num, 3, r.keyword_2,            _LEFT_ALIGN)
        _write_cell(ws, row_num, 4, r.total_link_strength,  _RIGHT_ALIGN)

    _auto_width(ws)
    _style_body_rows(ws, start_row=2)
    ws.freeze_panes = "A2"


# ---------------------------------------------------------------------------
# Sheet 4: Author
# ---------------------------------------------------------------------------

def _write_authors(wb: Workbook, rows: list[AuthorRow]) -> None:
    ws = wb.create_sheet("Author")
    headers = ["No", "Nama Author", "Frekuensi", "Link", "Total Link Strength"]
    _write_header_row(ws, headers)

    for i, r in enumerate(rows, start=1):
        row_num = i + 1
        _write_cell(ws, row_num, 1, i,                      _CENTER_ALIGN)
        _write_cell(ws, row_num, 2, r.name,                 _LEFT_ALIGN)
        _write_cell(ws, row_num, 3, r.frequency,            _RIGHT_ALIGN)
        _write_cell(ws, row_num, 4, r.link,                 _RIGHT_ALIGN)
        _write_cell(ws, row_num, 5, r.total_link_strength,  _RIGHT_ALIGN)

    _auto_width(ws)
    _style_body_rows(ws, start_row=2)
    ws.freeze_panes = "A2"


# ---------------------------------------------------------------------------
# Sheet 5: Co-authorship
# ---------------------------------------------------------------------------

def _write_coauthorship(wb: Workbook, rows: list[CoauthorshipRow]) -> None:
    ws = wb.create_sheet("Co-authorship")
    headers = ["No", "Author 1", "Author 2", "Total Link Strength"]
    _write_header_row(ws, headers)

    for i, r in enumerate(rows, start=1):
        row_num = i + 1
        _write_cell(ws, row_num, 1, i,                      _CENTER_ALIGN)
        _write_cell(ws, row_num, 2, r.author_1,             _LEFT_ALIGN)
        _write_cell(ws, row_num, 3, r.author_2,             _LEFT_ALIGN)
        _write_cell(ws, row_num, 4, r.total_link_strength,  _RIGHT_ALIGN)

    _auto_width(ws)
    _style_body_rows(ws, start_row=2)
    ws.freeze_panes = "A2"


# ---------------------------------------------------------------------------
# Sheet 6: Jurnal
# ---------------------------------------------------------------------------

def _write_journals(wb: Workbook, rows: list[JournalRow]) -> None:
    ws = wb.create_sheet("Jurnal")
    headers = ["No", "Nama Jurnal", "Frekuensi"]
    _write_header_row(ws, headers)

    for i, r in enumerate(rows, start=1):
        row_num = i + 1
        _write_cell(ws, row_num, 1, i,           _CENTER_ALIGN)
        _write_cell(ws, row_num, 2, r.name,      _LEFT_ALIGN)
        _write_cell(ws, row_num, 3, r.frequency, _RIGHT_ALIGN)

    _auto_width(ws)
    _style_body_rows(ws, start_row=2)
    ws.freeze_panes = "A2"


# ---------------------------------------------------------------------------
# Sheet 7: Publikasi per Tahun
# ---------------------------------------------------------------------------

def _write_per_year(wb: Workbook, rows: list[YearRow]) -> None:
    ws = wb.create_sheet("Publikasi per Tahun")
    headers = ["No", "Tahun", "Jumlah Publikasi"]
    _write_header_row(ws, headers)

    for i, r in enumerate(rows, start=1):
        row_num = i + 1
        _write_cell(ws, row_num, 1, i,        _CENTER_ALIGN)
        _write_cell(ws, row_num, 2, r.year,   _CENTER_ALIGN)
        _write_cell(ws, row_num, 3, r.count,  _RIGHT_ALIGN)

    _auto_width(ws)
    _style_body_rows(ws, start_row=2)
    ws.freeze_panes = "A2"


# ---------------------------------------------------------------------------
# Shared styling helpers
# ---------------------------------------------------------------------------

def _write_header_row(ws, headers: list[str]) -> None:
    """Tulis baris header dengan styling biru tua."""
    for col_idx, label in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col_idx, value=label)
        cell.font      = _HEADER_FONT
        cell.fill      = _HEADER_FILL
        cell.alignment = _CENTER_ALIGN
        cell.border    = _CELL_BORDER
    ws.row_dimensions[1].height = _HEADER_HEIGHT


def _write_cell(
    ws,
    row: int,
    col: int,
    value: Any,
    alignment: Alignment,
) -> None:
    """Tulis satu cell dengan value, alignment, font, dan border."""
    cell = ws.cell(row=row, column=col, value=value)
    cell.font      = _BODY_FONT
    cell.alignment = alignment
    cell.border    = _CELL_BORDER


def _style_body_rows(ws, start_row: int) -> None:
    """Set tinggi baris untuk semua baris data."""
    for row in ws.iter_rows(min_row=start_row, max_row=ws.max_row):
        ws.row_dimensions[row[0].row].height = _ROW_HEIGHT


def _auto_width(ws) -> None:
    """Set lebar kolom otomatis berdasarkan konten terpanjang di setiap kolom."""
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            try:
                cell_len = len(str(cell.value)) if cell.value is not None else 0
                max_len = max(max_len, cell_len)
            except Exception:
                pass
        # Batasi lebar antara _MIN_COL_WIDTH dan _MAX_COL_WIDTH
        width = max(_MIN_COL_WIDTH, min(max_len + _COL_PADDING, _MAX_COL_WIDTH))
        ws.column_dimensions[col_letter].width = width
