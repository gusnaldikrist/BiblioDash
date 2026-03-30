"""
BiblioDash — Custom Exception Classes

Setiap exception memiliki tanggung jawab tunggal (SRP).
Parser/Engine raise exception; API layer catch & convert ke HTTP response.
"""


class BiblioDashError(Exception):
    """Base exception untuk semua error BiblioDash."""
    pass


class FileValidationError(BiblioDashError):
    """File tidak ada, ekstensi salah, atau ukuran melebihi batas."""
    pass


class BibParseError(BiblioDashError):
    """File .bib tidak bisa diparsing — format rusak atau tidak valid."""
    pass


class EmptyDataError(BiblioDashError):
    """File .bib valid secara sintaks tapi tidak mengandung entri apapun."""
    pass
