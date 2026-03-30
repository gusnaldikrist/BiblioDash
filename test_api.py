"""
Test untuk api/index.py (Phase 1d) — jalankan: python test_api.py dari root BiblioDash/

Menggunakan Flask test client, tidak perlu server aktif.
Covers:
  - Health check endpoint
  - Upload sukses → .xlsx returned
  - No file → 400 ValidationError
  - Wrong extension → 400 ValidationError
  - Empty file → 400 ValidationError
  - File terlalu besar → 400 ValidationError (simulated)
  - Malformed .bib → 400 ParseError
  - CORS headers hadir di setiap response
"""

import io
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from api.index import app

client = app.test_client()
app.config["TESTING"] = True

# ── Fixture .bib minimal yang valid ──────────────────────────────────────────
VALID_BIB = b"""
@article{test1,
  title   = {Machine Learning Overview},
  author  = {Smith, John and Doe, Jane},
  journal = {AI Journal},
  year    = {2021},
  keywords= {machine learning, deep learning}
}
@article{test2,
  title   = {NLP Advances},
  author  = {Smith, John and Lee, Alice},
  journal = {NLP Letters},
  year    = {2022},
  keywords= {nlp, deep learning}
}
""".strip()

MALFORMED_BIB = b"this is not valid bibtex at all @@@@###"

print("=" * 44)
print("=== BiblioDash API Tests ===")
print("=" * 44)

# ── Test 1: Health check ─────────────────────────────────────────────────────
resp = client.get("/api/health")
assert resp.status_code == 200, f"Health check gagal: {resp.status_code}"
data = resp.get_json()
assert data["status"] == "ok"
print("✅ Health check OK")

# ── Test 2: Upload sukses ─────────────────────────────────────────────────────
resp = client.post(
    "/api/analyze",
    data={"file": (io.BytesIO(VALID_BIB), "test.bib")},
    content_type="multipart/form-data",
)
assert resp.status_code == 200, f"Upload sukses gagal: {resp.status_code} — {resp.data[:200]}"
assert resp.content_type == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", \
    f"MIME type salah: {resp.content_type}"
cd_header = resp.headers.get("Content-Disposition", "")
assert "attachment" in cd_header, f"Content-Disposition salah: {cd_header}"
assert "bibliodash_" in cd_header, f"Filename tidak mengandung 'bibliodash_': {cd_header}"
# Pastikan respons adalah file XLSX valid (magic bytes PK = ZIP header)
assert resp.data[:2] == b"PK", "Response bukan file ZIP/XLSX valid"
print("✅ Upload sukses + XLSX returned OK")

# ── Test 3: No file field ─────────────────────────────────────────────────────
resp = client.post("/api/analyze", data={}, content_type="multipart/form-data")
assert resp.status_code == 400, f"No-file harus 400, dapat {resp.status_code}"
err = resp.get_json()
assert err["error"] == "ValidationError", f"Error code salah: {err}"
print("✅ No file → 400 ValidationError OK")

# ── Test 4: Ekstensi salah (.txt bukan .bib) ──────────────────────────────────
resp = client.post(
    "/api/analyze",
    data={"file": (io.BytesIO(VALID_BIB), "data.txt")},
    content_type="multipart/form-data",
)
assert resp.status_code == 400
err = resp.get_json()
assert err["error"] == "ValidationError"
assert ".bib" in err["message"]
print("✅ Ekstensi salah → 400 ValidationError OK")

# ── Test 5: File kosong (0 byte) ──────────────────────────────────────────────
resp = client.post(
    "/api/analyze",
    data={"file": (io.BytesIO(b""), "empty.bib")},
    content_type="multipart/form-data",
)
assert resp.status_code == 400
err = resp.get_json()
assert err["error"] == "ValidationError"
assert "kosong" in err["message"].lower() or "0 byte" in err["message"]
print("✅ File kosong → 400 ValidationError OK")

# ── Test 6: File terlalu besar (> 4 MB) ──────────────────────────────────────
# Buat file 4MB + 1 byte
large_content = b"@" * (4 * 1024 * 1024 + 1)
resp = client.post(
    "/api/analyze",
    data={"file": (io.BytesIO(large_content), "large.bib")},
    content_type="multipart/form-data",
)
assert resp.status_code == 400, f"File besar harus 400, dapat {resp.status_code}"
err = resp.get_json()
assert err["error"] == "ValidationError"
assert "4 MB" in err["message"] or "melebihi" in err["message"]
print("✅ File terlalu besar → 400 ValidationError OK")

# ── Test 7: .bib malformed ────────────────────────────────────────────────────
resp = client.post(
    "/api/analyze",
    data={"file": (io.BytesIO(MALFORMED_BIB), "bad.bib")},
    content_type="multipart/form-data",
)
# Malformed bib: bisa ParseError (400) atau EmptyFile (400) tergantung parser
assert resp.status_code == 400, f"Malformed harus 400, dapat {resp.status_code}"
err = resp.get_json()
assert err["error"] in ("ParseError", "EmptyFile"), f"Error code tidak dikenal: {err}"
print("✅ Malformed .bib → 400 ParseError/EmptyFile OK")

# ── Test 8: CORS headers ──────────────────────────────────────────────────────
resp = client.post(
    "/api/analyze",
    data={"file": (io.BytesIO(VALID_BIB), "test.bib")},
    content_type="multipart/form-data",
)
assert "Access-Control-Allow-Origin" in resp.headers, "CORS header tidak ada"
assert resp.headers["Access-Control-Allow-Origin"] == "*"
print("✅ CORS headers OK")

# ── Test 9: OPTIONS preflight ─────────────────────────────────────────────────
resp = client.options("/api/analyze")
assert resp.status_code == 204, f"OPTIONS harus 204 No Content, dapat {resp.status_code}"
assert "Access-Control-Allow-Methods" in resp.headers
print("✅ OPTIONS preflight (204) OK")

print()
print("=" * 44)
print("All API tests passed!")
