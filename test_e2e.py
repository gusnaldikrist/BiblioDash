"""
Phase 1e: Validasi End-to-End BiblioDash Pipeline

Menjalankan pipeline lengkap: parse → analyze → generate XLSX
kemudian memverifikasi isi setiap sheet secara programatik.

Jalankan: python test_e2e.py dari root BiblioDash/

Fixture: fixtures/sample_tpbis.bib (14 entri, 7 author, 6 jurnal, 2020-2023)
  - 12 entri normal (author ganda, ada keywords)
  - 1 entri tanpa field 'keywords' (edge case: parser graceful)
  - 1 entri single-author (edge case: co-authorship = 0 untuk entri ini)

Model fields (dari api/models.py):
  SummaryData        : total_articles, total_unique_authors, total_unique_keywords,
                       total_unique_journals, year_range, avg_authors_per_article,
                       avg_keywords_per_article
  KeywordRow         : keyword, frequency, link, total_link_strength, year_median,
                       year_first, year_last
  CooccurrenceRow    : keyword_1, keyword_2, total_link_strength
  AuthorRow          : name, frequency, link, total_link_strength
  CoauthorshipRow    : author_1, author_2, total_link_strength
  JournalRow         : name, frequency
  YearRow            : year, count
  AnalysisResult     : summary, keywords, keyword_cooccurrence, authors,
                       author_coauthorship, journals, publications_per_year
"""

import sys
import os
import io

sys.path.insert(0, os.path.dirname(__file__))

import openpyxl

from api.parser import parse_bib
from api.engine import analyze
from api.generator import generate_xlsx

# ── Load fixture ──────────────────────────────────────────────────────────────
BIB_PATH = os.path.join(os.path.dirname(__file__), "fixtures", "sample_tpbis.bib")
with open(BIB_PATH, "rb") as f:
    raw = f.read()

print("=" * 52)
print("=== BiblioDash End-to-End Validation ===")
print("=" * 52)

# ── Step 1: Parse ─────────────────────────────────────────────────────────────
entries = parse_bib(raw)
# fixture  : 12 normal + 1 no-keywords + 1 single-author = 14
TOTAL_ENTRIES = 14
print(f"\n[1] Parser")
print(f"    Entri diparse      : {len(entries)}")
assert len(entries) == TOTAL_ENTRIES, \
    f"Ekspektasi {TOTAL_ENTRIES} entri, dapat {len(entries)}"
print(f"    ✅ Jumlah entri benar ({TOTAL_ENTRIES})")

e0 = entries[0]
assert e0.title,            "Entry harus punya title"
assert e0.year,             "Entry harus punya year"
assert len(e0.authors) > 0, "Entry harus punya author"
print("    ✅ Struktur entry valid (title, year, authors hadir)")

# Edge case: entri tanpa keywords tidak boleh crash parser
no_kw_entries = [e for e in entries if not e.keywords]
assert len(no_kw_entries) >= 1, \
    "Seharusnya ada ≥1 entri tanpa keywords (park2023survey)"
print(f"    ✅ Entri tanpa keywords ({len(no_kw_entries)} entri) di-parse tanpa error")

# Edge case: entri single-author ada di fixture
single_author_entries = [e for e in entries if len(e.authors) == 1]
assert len(single_author_entries) >= 1, \
    "Seharusnya ada ≥1 entri single-author (kim2022solo)"
print(f"    ✅ Entri single-author ({len(single_author_entries)} entri) di-parse tanpa error")

# ── Step 2: Analyze ───────────────────────────────────────────────────────────
result = analyze(entries)
print(f"\n[2] Engine")

# Summary — field sesuai SummaryData di models.py
s = result.summary
assert s.total_articles == TOTAL_ENTRIES, \
    f"total_articles: exp {TOTAL_ENTRIES}, dapat {s.total_articles}"
assert s.total_unique_authors > 0,     "total_unique_authors harus > 0"
assert s.total_unique_keywords > 0,    "total_unique_keywords harus > 0"
assert s.total_unique_journals > 0,    "total_unique_journals harus > 0"
assert "–" in s.year_range or "-" in s.year_range, \
    f"year_range format aneh: '{s.year_range}'"
assert s.avg_authors_per_article > 0,  "avg_authors_per_article harus > 0"
assert s.avg_keywords_per_article > 0, "avg_keywords_per_article harus > 0"
print(f"    total_articles          : {s.total_articles}")
print(f"    total_unique_authors    : {s.total_unique_authors}")
print(f"    total_unique_keywords   : {s.total_unique_keywords}")
print(f"    total_unique_journals   : {s.total_unique_journals}")
print(f"    year_range              : {s.year_range}")
print(f"    avg_authors/article     : {s.avg_authors_per_article:.2f}")
print(f"    avg_keywords/article    : {s.avg_keywords_per_article:.2f}")
print("    ✅ Summary valid")

# Keywords — field: keyword, frequency
assert len(result.keywords) > 0, "Harus ada data keyword"
kw0 = result.keywords[0]
assert kw0.keyword
assert kw0.frequency > 0
freqs = [k.frequency for k in result.keywords]
assert freqs == sorted(freqs, reverse=True), "Keywords harus sorted desc by frequency"
print(f"\n    Keywords unik           : {len(result.keywords)}")
print(f"    Top keyword             : '{kw0.keyword}' ({kw0.frequency}x)")
# deep learning muncul di banyak artikel — harus ranknya tinggi
top_kws = [k.keyword for k in result.keywords[:5]]
assert "deep learning" in top_kws, \
    f"'deep learning' seharusnya top-5 keyword, top-5 saat ini: {top_kws}"
print("    ✅ Keywords valid dan tersortir")

# Keyword Co-occurrence — field: keyword_1, keyword_2, total_link_strength
assert len(result.keyword_cooccurrence) > 0, "Harus ada keyword co-occurrence"
co0 = result.keyword_cooccurrence[0]
assert co0.keyword_1 and co0.keyword_2
assert co0.keyword_1 != co0.keyword_2
assert co0.total_link_strength > 0
print(f"\n    Keyword co-occ pairs    : {len(result.keyword_cooccurrence)}")
print(f"    Top pair                : '{co0.keyword_1}' ↔ '{co0.keyword_2}' (ls={co0.total_link_strength})")
print("    ✅ Keyword co-occurrence valid")

# Authors — field: name, frequency
assert len(result.authors) > 0
au0 = result.authors[0]
assert au0.name
assert au0.frequency > 0
author_names = [a.name for a in result.authors]
assert any("Smith" in a for a in author_names), "Smith harus ada di authors"
assert any("Doe" in a for a in author_names),   "Doe harus ada di authors"
freqs_au = [a.frequency for a in result.authors]
assert freqs_au == sorted(freqs_au, reverse=True), "Authors harus sorted desc"
print(f"\n    Authors unik            : {len(result.authors)}")
print(f"    Top author              : '{au0.name}' ({au0.frequency} doc)")
print("    ✅ Authors valid dan tersortir")

# Co-authorship — field: author_1, author_2, total_link_strength
assert len(result.author_coauthorship) > 0, "Harus ada co-authorship"
ca0 = result.author_coauthorship[0]
assert ca0.author_1 and ca0.author_2
assert ca0.author_1 != ca0.author_2
assert ca0.total_link_strength > 0
print(f"\n    Co-authorship pairs     : {len(result.author_coauthorship)}")
print(f"    Top pair                : '{ca0.author_1}' ↔ '{ca0.author_2}' (ls={ca0.total_link_strength})")
print("    ✅ Co-authorship valid")

# Journals — field: name, frequency
assert len(result.journals) > 0
j0 = result.journals[0]
assert j0.name
assert j0.frequency > 0
freqs_j = [j.frequency for j in result.journals]
assert freqs_j == sorted(freqs_j, reverse=True), "Journals harus sorted desc"
# JAIR punya: smith2020, wang2021, smith2022, santos2023, park2023survey = 5 artikel
assert j0.frequency >= 5, \
    f"JAIR seharusnya ≥5 pub, dapat {j0.frequency}"
print(f"\n    Journals unik           : {len(result.journals)}")
print(f"    Top journal             : '{j0.name}' ({j0.frequency} pub)")
for j in result.journals:
    print(f"      {j.frequency}x  {j.name}")
print("    ✅ Journals valid dan tersortir")

# Publications per Year — field: year, count
assert len(result.publications_per_year) > 0
py_years = [p.year for p in result.publications_per_year]
assert py_years == sorted(py_years), "Year list harus sorted asc"
assert 2020 in py_years and 2023 in py_years
total_from_yearly = sum(p.count for p in result.publications_per_year)
assert total_from_yearly == TOTAL_ENTRIES, \
    f"Total publikasi per tahun harus {TOTAL_ENTRIES}, dapat {total_from_yearly}"
print(f"\n    Years covered           : {py_years}")
for p in result.publications_per_year:
    print(f"      {p.year}: {p.count} publikasi")
print(f"    ✅ Publications per year valid (sum={TOTAL_ENTRIES})")

# ── Step 3: Generate XLSX ─────────────────────────────────────────────────────
print(f"\n[3] Generator XLSX")
buf = generate_xlsx(result)
buf.seek(0)
wb = openpyxl.load_workbook(buf)

EXPECTED_SHEETS = [
    "Summary Dataset",
    "Kata Kunci",
    "Co-occurrence KW",
    "Author",
    "Co-authorship",
    "Jurnal",
    "Publikasi per Tahun",
]
assert wb.sheetnames == EXPECTED_SHEETS, \
    f"Sheet tidak cocok:\n  Ekspektasi: {EXPECTED_SHEETS}\n  Dapat: {wb.sheetnames}"
print(f"    ✅ Semua {len(EXPECTED_SHEETS)} sheet hadir")

# Verifikasi header dan keberadaan data di setiap sheet
HEADER_CHECKS = {
    "Summary Dataset":    ("Metrik",       "Nilai"),
    "Kata Kunci":         ("No",            "Kata Kunci"),
    "Co-occurrence KW":   ("No",            "Kata Kunci 1"),
    "Author":             ("No",            "Nama Author"),
    "Co-authorship":      ("No",            "Author 1"),
    "Jurnal":             ("No",            "Nama Jurnal"),
    "Publikasi per Tahun":("No",            "Tahun"),
}

for sheet_name, (col_a, col_b) in HEADER_CHECKS.items():
    ws = wb[sheet_name]
    cell_a1 = ws.cell(1, 1).value
    cell_b1 = ws.cell(1, 2).value
    assert cell_a1 == col_a, \
        f"[{sheet_name}] A1: ekspektasi '{col_a}', dapat '{cell_a1}'"
    assert cell_b1 == col_b, \
        f"[{sheet_name}] B1: ekspektasi '{col_b}', dapat '{cell_b1}'"
    data_row = ws.cell(2, 1).value
    assert data_row is not None, f"[{sheet_name}] Sheet kosong"
    row_count = ws.max_row - 1
    print(f"    ✅ [{sheet_name:25s}] header OK | {row_count:3d} baris data")

# Summary sheet: verifikasi semua 7 metrik sekaligus
ws_sum = wb["Summary Dataset"]
summary_map = {ws_sum.cell(r, 1).value: ws_sum.cell(r, 2).value
               for r in range(2, ws_sum.max_row + 1)}

EXPECTED_SUMMARY = {
    "Total Artikel":              TOTAL_ENTRIES,
    "Total Author Unik":          s.total_unique_authors,
    "Total Keyword Unik":         s.total_unique_keywords,
    "Total Jurnal Unik":          s.total_unique_journals,
    "Rentang Tahun":              s.year_range,
    "Rata-rata Author/Artikel":   round(s.avg_authors_per_article, 2),
    "Rata-rata Keyword/Artikel":  round(s.avg_keywords_per_article, 2),
}

for label, expected_val in EXPECTED_SUMMARY.items():
    actual_val = summary_map.get(label)
    assert actual_val == expected_val, \
        f"Summary '{label}': exp {expected_val!r}, dapat {actual_val!r}"

print(f"\n    ✅ Summary sheet — semua {len(EXPECTED_SUMMARY)} metrik valid")
print(f"    Metrik: {summary_map}")

# Publications per Year: 4 tahun unik (2020–2023)
ws_year = wb["Publikasi per Tahun"]
year_rows = [ws_year.cell(r, 2).value for r in range(2, ws_year.max_row + 1)]  # col B = Tahun
assert set(year_rows) == {2020, 2021, 2022, 2023}, \
    f"Tahun tidak lengkap: {set(year_rows)}"
print(f"    ✅ Publikasi per Tahun memuat semua 4 tahun (2020–2023)")

# ── Final ─────────────────────────────────────────────────────────────────────
print()
print("=" * 52)
print("✅  ALL PHASE 1e VALIDATIONS PASSED!")
print(f"    Input  : {TOTAL_ENTRIES} entri BibTeX ({len(result.authors)} author, {len(result.journals)} jurnal)")
print(f"    Output : XLSX {len(EXPECTED_SHEETS)} sheet, semua terverifikasi")
print(f"    Edge cases: no-keyword ({len(no_kw_entries)} entri), single-author ({len(single_author_entries)} entri)")
print("=" * 52)
