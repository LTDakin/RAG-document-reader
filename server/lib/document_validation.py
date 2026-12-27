import hashlib
from pathlib import Path

from fastapi import UploadFile

SUPPORTED_EXTENSIONS = {".txt", ".pdf", ".docx"}
MIN_DOCUMENT_SIZE_BYTES = 2_048  # ~2 KB
MAX_DOCUMENT_SIZE_BYTES = 5_242_880  # ~5 MB


def _get_document_extension(document: UploadFile) -> str:
    # Path.suffix gives us ".pdf" from "report.pdf". We lowercase so ".PDF"
    # and ".pdf" are treated the same.
    return Path(document.filename or "").suffix.lower()


def _get_document_size_bytes(document: UploadFile) -> int:
    # UploadFile wraps a file-like object. We seek to the end to measure its
    # size, then seek back to the start so the document can still be read/saved.
    document.file.seek(0, 2)
    size = document.file.tell()
    document.file.seek(0)
    return size


def _hash_document(document: UploadFile) -> str:
    # A hash is a fixed-size "fingerprint" of the document's bytes. If two
    # documents have the same SHA-256 hash, their contents are (for practical
    # purposes) identical. We read in chunks so we don't load the whole
    # document at once.
    hasher = hashlib.sha256()
    document.file.seek(0)
    while True:
        chunk = document.file.read(8192)
        if not chunk:
            break
        hasher.update(chunk)
    document.file.seek(0)
    return hasher.hexdigest()


def _is_valid_size(document: UploadFile) -> bool:
    document_size = _get_document_size_bytes(document)
    return MIN_DOCUMENT_SIZE_BYTES <= document_size <= MAX_DOCUMENT_SIZE_BYTES


def _is_valid_extension(document: UploadFile) -> bool:
    return _get_document_extension(document) in SUPPORTED_EXTENSIONS


def _is_not_duplicate(content_hash: str, existing_hashes: set[str]) -> bool:
    return content_hash not in existing_hashes


def validate_document(
    document: UploadFile, existing_hashes: set[str]
) -> tuple[bool, str | None, str | None]:
    """Validate an uploaded document.

    Returns (is_valid, error_message, content_hash).
    The content_hash is returned so the caller can store it without hashing twice.
    """
    if not _is_valid_extension(document):
        allowed = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        return False, f"Unsupported document type. Allowed: {allowed}", None

    if not _is_valid_size(document):
        return (
            False,
            f"Document size must be between {MIN_DOCUMENT_SIZE_BYTES} and {MAX_DOCUMENT_SIZE_BYTES} bytes.",
            None,
        )

    content_hash = _hash_document(document)
    if not _is_not_duplicate(content_hash, existing_hashes):
        return False, "This document has already been uploaded.", content_hash

    return True, None, content_hash
