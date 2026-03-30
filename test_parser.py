"""Smoke test for parser.py — jalankan: python test_parser.py dari root BiblioDash/."""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from api.parser import parse_bib
from api.exceptions import BibParseError, EmptyDataError

# ── Test 1: Normal parsing ───────────────────────────────────────────────
SAMPLE_BIB = b"""
@article{smith2020,
  title    = {Machine Learning in Education},
  author   = {Smith, John and Doe, Jane and Garcia, Maria},
  journal  = {Journal of AI Research},
  year     = {2020},
  keywords = {machine learning, education, deep learning}
}
@article{jones2021,
  title    = {Deep Learning Applications},
  author   = {Jones, Robert},
  journal  = {AI Letters},
  year     = {2021},
  keywords = {deep learning, neural networks}
}
@article{noyear,
  title    = {An Entry Without Year},
  author   = {Anonymous},
  journal  = {Unknown Journal},
  keywords = {other}
}
@article{nokeywords,
  title  = {An Entry Without Keywords},
  author = {Solo, Han},
  year   = {2022},
}
"""

entries = parse_bib(SAMPLE_BIB)
print(f"Test 1 — Normal: Parsed {len(entries)} entries")
assert len(entries) == 4
assert entries[0].authors == ["John Smith", "Jane Doe", "Maria Garcia"]
assert entries[0].keywords == ["machine learning", "education", "deep learning"]
assert entries[0].year == 2020
assert entries[2].year is None
assert entries[3].keywords == []
print("  ✅ Passed\n")

# ── Test 2: Fix #4 — Semicolon keyword separator ─────────────────────────
SEMICOLON_BIB = b"""
@article{semi2020,
  title    = {Semicolon Test},
  author   = {Author, A},
  year     = {2020},
  keywords = {keyword one; keyword two; keyword three}
}
"""
entries2 = parse_bib(SEMICOLON_BIB)
print(f"Test 2 — Semicolon keywords: {entries2[0].keywords}")
assert entries2[0].keywords == ["keyword one", "keyword two", "keyword three"], \
    f"Got: {entries2[0].keywords}"
print("  ✅ Passed\n")

# ── Test 3: Fix #4 — Mixed comma + semicolon ────────────────────────────
MIXED_BIB = b"""
@article{mixed2020,
  title    = {Mixed Test},
  author   = {Author, B},
  year     = {2020},
  keywords = {alpha; beta, gamma; delta}
}
"""
entries3 = parse_bib(MIXED_BIB)
print(f"Test 3 — Mixed separators: {entries3[0].keywords}")
assert entries3[0].keywords == ["alpha", "beta", "gamma", "delta"], \
    f"Got: {entries3[0].keywords}"
print("  ✅ Passed\n")

# ── Test 4: Fix #3 — Empty file → EmptyDataError ─────────────────────────
print("Test 4 — Empty file:")
try:
    parse_bib(b"")
    assert False, "Should have raised EmptyDataError"
except EmptyDataError as e:
    print(f"  ✅ EmptyDataError raised: {e}\n")

# ── Test 5: Fix #3 — Malformed bib → BibParseError ───────────────────────
print("Test 5 — Malformed bib (broken entries):")
MALFORMED_BIB = b"""
@article{broken
  title = {No closing brace
  author = {Missing stuff
"""
try:
    result = parse_bib(MALFORMED_BIB)
    # bibtexparser may or may not parse this — if entries=0, BibParseError should be raised
    if len(result) == 0:
        assert False, "Should have raised BibParseError for malformed"
    else:
        print(f"  ℹ️  bibtexparser still parsed {len(result)} entry (lenient parser)\n")
except BibParseError as e:
    print(f"  ✅ BibParseError raised: {e}\n")
except EmptyDataError as e:
    print(f"  ✅ EmptyDataError raised (no valid entries): {e}\n")

# ── Test 6: Fix #2 — Import works from package context ───────────────────
print("Test 6 — Import from package context:")
import importlib
mod = importlib.import_module("api.parser")
assert hasattr(mod, "parse_bib")
print("  ✅ Passed\n")

print("=" * 40)
print("All tests passed!")
