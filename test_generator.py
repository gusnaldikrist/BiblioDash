"""Test untuk generator.py — jalankan: python test_generator.py dari root BiblioDash/."""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import io
from openpyxl import load_workbook
from api.models import BibEntry
from api.engine import analyze
from api.generator import generate_xlsx

# ── Fixture — reuse dari test_engine.py ──────────────────────────────────
entries = [
    BibEntry("art1", "Article 1",
             ["Alice Smith", "Bob Jones"],
             ["machine learning", "nlp", "deep learning"],
             "AI Journal", 2020),
    BibEntry("art2", "Article 2",
             ["Alice Smith", "Carol White"],
             ["machine learning", "computer vision"],
             "AI Journal", 2021),
    BibEntry("art3", "Article 3",
             ["Bob Jones"],
             ["nlp", "deep learning"],
             "NLP Letters", 2021),
    BibEntry("art4", "Article 4 – no year",
             ["Dave Brown"],
             ["other"],
             "", None),
]

result  = analyze(entries)
buf     = generate_xlsx(result)

assert isinstance(buf, io.BytesIO), "generate_xlsx harus return BytesIO"
assert buf.tell() == 0, "Buffer harus sudah di-seek(0)"

wb = load_workbook(buf)
print(f"Sheets: {wb.sheetnames}\n")

EXPECTED_SHEETS = [
    "Summary Dataset",
    "Kata Kunci",
    "Co-occurrence KW",
    "Author",
    "Co-authorship",
    "Jurnal",
    "Publikasi per Tahun",
]
assert wb.sheetnames == EXPECTED_SHEETS, f"Sheet names mismatch: {wb.sheetnames}"
print("✅ Sheet names OK\n")

# ── Sheet 1: Summary ──────────────────────────────────────────────────────
ws = wb["Summary Dataset"]
print("=== Summary Dataset ===")
for row in ws.iter_rows(values_only=True):
    print(f"  {row}")

# Cek header
assert ws.cell(1, 1).value == "Metrik"
assert ws.cell(1, 2).value == "Nilai"
# Cek baris pertama data
assert ws.cell(2, 1).value == "Total Artikel"
assert ws.cell(2, 2).value == 4
print("✅ Summary OK\n")

# ── Sheet 2: Kata Kunci ───────────────────────────────────────────────────
ws = wb["Kata Kunci"]
headers = [ws.cell(1, c).value for c in range(1, 9)]
print(f"=== Kata Kunci headers: {headers}")
assert headers[0] == "No"
assert headers[1] == "Kata Kunci"
assert headers[2] == "Frekuensi"
assert headers[7] == "Tahun Terakhir"

# Row 2 = keyword terpopuler (frequency desc)
kw_first = ws.cell(2, 2).value
freq_first = ws.cell(2, 3).value
print(f"  Top keyword: '{kw_first}' freq={freq_first}")
assert freq_first == 2, "Keyword pertama harus frequency 2"
print("✅ Kata Kunci OK\n")

# ── Sheet 3: Co-occurrence KW ─────────────────────────────────────────────
ws = wb["Co-occurrence KW"]
headers = [ws.cell(1, c).value for c in range(1, 5)]
print(f"=== Co-occurrence KW headers: {headers}")
assert headers == ["No", "Kata Kunci 1", "Kata Kunci 2", "Total Link Strength"]
# Baris pertama = pasangan dengan strength tertinggi (deep learning + nlp = 2)
top_kw1 = ws.cell(2, 2).value
top_kw2 = ws.cell(2, 3).value
top_str = ws.cell(2, 4).value
print(f"  Top pair: ({top_kw1}, {top_kw2}) → {top_str}")
assert top_str == 2
print("✅ Co-occurrence KW OK\n")

# ── Sheet 4: Author ───────────────────────────────────────────────────────
ws = wb["Author"]
headers = [ws.cell(1, c).value for c in range(1, 6)]
print(f"=== Author headers: {headers}")
assert headers == ["No", "Nama Author", "Frekuensi", "Link", "Total Link Strength"]
top_author = ws.cell(2, 2).value
print(f"  Top author: {top_author}")
assert top_author in ("Alice Smith", "Bob Jones")  # keduanya freq=2
print("✅ Author OK\n")

# ── Sheet 5: Co-authorship ────────────────────────────────────────────────
ws = wb["Co-authorship"]
assert ws.cell(1, 2).value == "Author 1"
assert ws.cell(1, 3).value == "Author 2"
row_count = ws.max_row - 1  # exclude header
print(f"=== Co-authorship: {row_count} pasangan")
assert row_count == 2  # Alice-Bob, Alice-Carol
print("✅ Co-authorship OK\n")

# ── Sheet 6: Jurnal ───────────────────────────────────────────────────────
ws = wb["Jurnal"]
assert ws.cell(1, 2).value == "Nama Jurnal"
top_journal = ws.cell(2, 2).value
top_freq    = ws.cell(2, 3).value
print(f"=== Jurnal: top='{top_journal}' freq={top_freq}")
assert top_journal == "AI Journal"
assert top_freq == 2
# art4 tidak punya journal → tidak muncul
journal_values = [ws.cell(r, 2).value for r in range(2, ws.max_row + 1)]
assert "" not in journal_values, "Empty journal tidak boleh masuk"
print("✅ Jurnal OK\n")

# ── Sheet 7: Publikasi per Tahun ──────────────────────────────────────────
ws = wb["Publikasi per Tahun"]
assert ws.cell(1, 2).value == "Tahun"
years = [ws.cell(r, 2).value for r in range(2, ws.max_row + 1)]
counts = [ws.cell(r, 3).value for r in range(2, ws.max_row + 1)]
print(f"=== Publikasi per Tahun: {list(zip(years, counts))}")
assert years == [2020, 2021], f"Years harusnya ascending: {years}"
assert counts == [1, 2]
assert None not in years   # art4 (no year) tidak masuk
print("✅ Publikasi per Tahun OK\n")

# ── Styling check ─────────────────────────────────────────────────────────
ws = wb["Kata Kunci"]
header_cell = ws.cell(1, 1)
assert header_cell.font.bold is True, "Header harus bold"
assert header_cell.font.color.rgb.endswith("FFFFFF"), f"Header font color salah: {header_cell.font.color.rgb}"
print("✅ Styling (header bold + white font) OK\n")

print("=" * 40)
print("All generator tests passed!")
