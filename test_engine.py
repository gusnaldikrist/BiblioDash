"""Smoke test for engine.py — jalankan: python test_engine.py dari root BiblioDash/."""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from api.models import BibEntry
from api.engine import analyze

# ── Fixture data ──────────────────────────────────────────────────────────
entries = [
    BibEntry(
        entry_id="art1",
        title="Article 1",
        authors=["Alice Smith", "Bob Jones"],
        keywords=["machine learning", "nlp", "deep learning"],
        journal="AI Journal",
        year=2020,
    ),
    BibEntry(
        entry_id="art2",
        title="Article 2",
        authors=["Alice Smith", "Carol White"],
        keywords=["machine learning", "computer vision"],
        journal="AI Journal",
        year=2021,
    ),
    BibEntry(
        entry_id="art3",
        title="Article 3",
        authors=["Bob Jones"],
        keywords=["nlp", "deep learning"],
        journal="NLP Letters",
        year=2021,
    ),
    BibEntry(
        entry_id="art4",
        title="Article 4 – no year",
        authors=["Dave Brown"],
        keywords=["other"],
        journal="",
        year=None,
    ),
]

result = analyze(entries)

# ── Test Summary ──────────────────────────────────────────────────────────
print("=== Summary ===")
s = result.summary
print(f"  total_articles           : {s.total_articles}")
print(f"  total_unique_authors     : {s.total_unique_authors}")
print(f"  total_unique_keywords    : {s.total_unique_keywords}")
print(f"  total_unique_journals    : {s.total_unique_journals}")
print(f"  year_range               : {s.year_range}")
print(f"  avg_authors_per_article  : {s.avg_authors_per_article}")
print(f"  avg_keywords_per_article : {s.avg_keywords_per_article}")

assert s.total_articles == 4
assert s.total_unique_authors == 4          # Alice, Bob, Carol, Dave
assert s.total_unique_keywords == 5         # ml, nlp, dl, cv, other
assert s.total_unique_journals == 2         # AI Journal, NLP Letters (art4 kosong)
assert s.year_range == "2020 – 2021"
assert s.avg_authors_per_article == round((2+2+1+1)/4, 2)  # 1.5
assert s.avg_keywords_per_article == round((3+2+2+1)/4, 2) # 2.0
print("  ✅ Summary OK\n")

# ── Test Keywords ─────────────────────────────────────────────────────────
print("=== Keywords ===")
kws = {r.keyword: r for r in result.keywords}
for r in result.keywords:
    print(f"  {r.keyword:<20} freq={r.frequency} link={r.link} tls={r.total_link_strength} "
          f"median={r.year_median} first={r.year_first} last={r.year_last}")

# "machine learning" muncul di art1 (2020) dan art2 (2021)
assert kws["machine learning"].frequency == 2
assert kws["machine learning"].year_first == 2020
assert kws["machine learning"].year_last  == 2021

# "nlp" muncul di art1 dan art3
assert kws["nlp"].frequency == 2

# "other" hanya di art4 (no year) → year_median None
assert kws["other"].frequency == 1
assert kws["other"].year_median is None
print("  ✅ Keywords OK\n")

# ── Test Keyword Co-occurrence ────────────────────────────────────────────
print("=== Keyword Co-occurrence ===")
for r in result.keyword_cooccurrence[:5]:
    print(f"  ({r.keyword_1}, {r.keyword_2}) → {r.total_link_strength}")

cooc_pairs = {(r.keyword_1, r.keyword_2): r.total_link_strength
              for r in result.keyword_cooccurrence}
# art1: ml+nlp, ml+dl, nlp+dl  → masing-masing strength=1 atau 2
# art3: nlp+dl → strength +=1
assert cooc_pairs[("deep learning", "nlp")] == 2    # art1 dan art3
assert cooc_pairs[("deep learning", "machine learning")] == 1   # art1 saja
print("  ✅ Keyword Co-occurrence OK\n")

# ── Test Authors ──────────────────────────────────────────────────────────
print("=== Authors ===")
authr = {r.name: r for r in result.authors}
for r in result.authors:
    print(f"  {r.name:<15} freq={r.frequency} link={r.link} tls={r.total_link_strength}")

assert authr["Alice Smith"].frequency == 2
assert authr["Alice Smith"].link == 2           # Bob dan Carol
# Art1: Alice-Bob (str=1), Art2: Alice-Carol (str=1) → TLS Alice = 2
assert authr["Alice Smith"].total_link_strength == 2
assert authr["Bob Jones"].link == 1             # only Alice (art1)
assert authr["Dave Brown"].link == 0            # solo author
print("  ✅ Authors OK\n")

# ── Test Co-authorship ────────────────────────────────────────────────────
print("=== Co-authorship ===")
for r in result.author_coauthorship:
    print(f"  ({r.author_1}, {r.author_2}) → {r.total_link_strength}")

coauth_pairs = {(r.author_1, r.author_2): r.total_link_strength
                for r in result.author_coauthorship}
assert ("Alice Smith", "Bob Jones") in coauth_pairs
assert coauth_pairs[("Alice Smith", "Bob Jones")] == 1
assert ("Alice Smith", "Carol White") in coauth_pairs
# Bob tidak co-author dengan Carol
assert ("Bob Jones", "Carol White") not in coauth_pairs
print("  ✅ Co-authorship OK\n")

# ── Test Journals ─────────────────────────────────────────────────────────
print("=== Journals ===")
journals = {r.name: r.frequency for r in result.journals}
print(f"  {journals}")
assert journals["AI Journal"] == 2
assert journals["NLP Letters"] == 1
assert "" not in journals           # art4 kosong tidak dimasukkan
print("  ✅ Journals OK\n")

# ── Test Publications per Year ────────────────────────────────────────────
print("=== Publications per Year ===")
years = {r.year: r.count for r in result.publications_per_year}
print(f"  {years}")
assert years[2020] == 1
assert years[2021] == 2
assert None not in years            # art4 (no year) tidak dihitung
# Harus sorted ascending
year_list = [r.year for r in result.publications_per_year]
assert year_list == sorted(year_list)
print("  ✅ Publications per Year OK\n")

print("=" * 40)
print("All engine tests passed!")
