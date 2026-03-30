"""
BiblioDash — API Layer (1d)

Entry point Flask untuk Vercel Serverless Functions.
Tanggung jawab:
  1. Terima multipart/form-data upload file .bib
  2. Validasi input (keberadaan file, ekstensi .bib, ukuran ≤ 4 MB)
  3. Orkestrasi pipeline: parse → analyze → generate
  4. Return .xlsx via HTTP atau JSON error yang konsisten
  5. CORS headers agar dapat dipanggil dari frontend (Vercel / localhost)

Tidak mengandung business logic — semua didelegate ke layer di bawahnya.
Kompatibilitas: Python 3.9+, Flask 3.x
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from flask import Flask, jsonify, request, send_file
from flask import Response as FlaskResponse
from werkzeug.datastructures import FileStorage

try:
    from api.parser import parse_bib
    from api.engine import analyze
    from api.generator import generate_xlsx
    from api.exceptions import (
        FileValidationError,
        BibParseError,
        EmptyDataError,
    )
except ImportError:
    from parser import parse_bib          # type: ignore[no-redef]
    from engine import analyze            # type: ignore[no-redef]
    from generator import generate_xlsx   # type: ignore[no-redef]
    from exceptions import (             # type: ignore[no-redef]
        FileValidationError,
        BibParseError,
        EmptyDataError,
    )


# ---------------------------------------------------------------------------
# Konfigurasi
# ---------------------------------------------------------------------------

_MAX_FILE_SIZE_BYTES = 4 * 1024 * 1024   # 4 MB
_ALLOWED_EXTENSION   = ".bib"
_XLSX_MIME           = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)


# ---------------------------------------------------------------------------
# CORS middleware — izinkan semua origin di development; restrict di produksi
# ---------------------------------------------------------------------------

@app.after_request
def _add_cors_headers(response: FlaskResponse) -> FlaskResponse:
    """Tambahkan CORS headers ke setiap response."""
    response.headers["Access-Control-Allow-Origin"]  = "*"
    response.headers["Access-Control-Allow-Methods"] = "POST, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


@app.route("/api/analyze", methods=["OPTIONS"])
def _cors_preflight() -> FlaskResponse:
    """Handle preflight OPTIONS request dari browser (204 No Content = standar CORS)."""
    return "", 204


# ---------------------------------------------------------------------------
# Endpoint utama
# ---------------------------------------------------------------------------

@app.route("/api/analyze", methods=["POST"])
def analyze_bib() -> FlaskResponse:
    """Terima file .bib, proses, kembalikan file .xlsx.

    Request:
        POST multipart/form-data dengan field 'file' berisi file .bib

    Response (sukses):
        200  application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
             Content-Disposition: attachment; filename="bibliodash_<timestamp>.xlsx"

    Response (error):
        400  JSON {"error": "ValidationError", "message": "..."}  — file tidak ada / ekstensi salah / kosong / > 4 MB
        400  JSON {"error": "ParseError",      "message": "..."}  — BibTeX tidak dapat diparse
        400  JSON {"error": "EmptyFile",       "message": "..."}  — tidak ada entri valid
        500  JSON {"error": "InternalError",   "message": "..."}  — kesalahan server tak terduga
    """
    try:
        # ── Step 1: Validasi upload ──────────────────────────────────────────
        file = _validate_upload()

        # ── Step 2: Parse .bib ───────────────────────────────────────────────
        raw_bytes: bytes = file.read()
        entries = parse_bib(raw_bytes)

        logger.info("Parsed %d entries dari '%s'", len(entries), file.filename)

        # ── Step 3: Analisis bibliometrik ─────────────────────────────────────
        result = analyze(entries)

        # ── Step 4: Generate .xlsx ────────────────────────────────────────────
        xlsx_buffer = generate_xlsx(result)

        timestamp   = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        output_name = f"bibliodash_{timestamp}.xlsx"

        logger.info("Berhasil generate XLSX '%s'", output_name)

        return send_file(
            xlsx_buffer,
            mimetype=_XLSX_MIME,
            as_attachment=True,
            download_name=output_name,
        )

    except FileValidationError as exc:
        logger.warning("Validasi gagal: %s", exc)
        return _error_response("ValidationError", str(exc), 400)

    except BibParseError as exc:
        logger.warning("Parse gagal: %s", exc)
        return _error_response("ParseError", str(exc), 400)

    except EmptyDataError as exc:
        logger.warning("File kosong: %s", exc)
        return _error_response("EmptyFile", str(exc), 400)

    except Exception as exc:           # noqa: BLE001
        logger.exception("Error tidak terduga: %s", exc)
        return _error_response("InternalError", "Terjadi kesalahan server.", 500)


# ---------------------------------------------------------------------------
# Health check — berguna untuk Vercel cold start monitoring
# ---------------------------------------------------------------------------

@app.route("/api/health", methods=["GET"])
def health_check() -> FlaskResponse:
    """Kembalikan status OK agar monitoring tahu server hidup."""
    return jsonify({"status": "ok", "service": "bibliodash-api"}), 200


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def _validate_upload() -> FileStorage:
    """Validasi file upload dari request.

    Raises:
        FileValidationError: Jika file tidak ada, ekstensi salah, atau terlalu besar.

    Returns:
        FileStorage: Object file yang sudah divalidasi.
    """
    # Cek apakah ada field 'file' dalam request
    if "file" not in request.files:
        raise FileValidationError(
            "Tidak ada file yang diunggah. Sertakan field 'file' dalam form-data."
        )

    file: FileStorage = request.files["file"]

    # Cek filename tidak kosong (bisa terjadi jika browser mengirim empty field)
    if not file.filename:
        raise FileValidationError(
            "Nama file kosong. Pastikan file .bib dipilih sebelum mengunggah."
        )

    # Cek ekstensi
    filename_lower = file.filename.lower()
    if not filename_lower.endswith(_ALLOWED_EXTENSION):
        raise FileValidationError(
            f"Ekstensi file tidak valid. Hanya file '{_ALLOWED_EXTENSION}' yang didukung. "
            f"File yang diterima: '{file.filename}'"
        )

    # Cek ukuran — baca ke memory sementara untuk cek size
    # Flask/Werkzeug tidak menyediakan Content-Length yang reliabel untuk multipart,
    # jadi kita baca dulu kemudian seek kembali
    file.seek(0, 2)           # seek ke akhir
    size = file.tell()        # posisi = ukuran
    file.seek(0)              # reset ke awal

    if size == 0:
        raise FileValidationError(
            "File kosong (0 byte). Pastikan file .bib tidak kosong."
        )

    if size > _MAX_FILE_SIZE_BYTES:
        size_mb = size / (1024 * 1024)
        raise FileValidationError(
            f"Ukuran file ({size_mb:.1f} MB) melebihi batas maksimal 4 MB. "
            "Coba pecah dataset menjadi beberapa file yang lebih kecil."
        )

    return file


def _error_response(error_code: str, message: str, status: int) -> FlaskResponse:
    """Format error response JSON yang konsisten.

    Args:
        error_code: Kode error mesin (ValidationError, ParseError, dll.)
        message:    Pesan yang dapat dibaca manusia.
        status:     HTTP status code.

    Returns:
        Flask JSON response dengan status code.
    """
    return jsonify({"error": error_code, "message": message}), status  # type: ignore[return-value]


# ---------------------------------------------------------------------------
# Entry point — hanya untuk pengembangan lokal
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True, port=5000)
