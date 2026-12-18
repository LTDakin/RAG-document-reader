import hashlib
from pathlib import Path

from fastapi import UploadFile

SUPPORTED_EXTENSIONS = {".txt", ".pdf", ".docx"}
MIN_FILE_SIZE_BYTES = 2_048  # ~2 KB
MAX_FILE_SIZE_BYTES = 5_242_880  # ~5 MB


def _get_file_extension(file: UploadFile) -> str:
    # Path.suffix gives us ".pdf" from "report.pdf". We lowercase so ".PDF"
    # and ".pdf" are treated the same.
    return Path(file.filename or "").suffix.lower()


def _get_file_size_bytes(file: UploadFile) -> int:
    # UploadFile wraps a file-like object. We seek to the end to measure its
    # size, then seek back to the start so the file can still be read/saved.
    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)
    return size


def _hash_file(file: UploadFile) -> str:
    # A hash is a fixed-size "fingerprint" of the file's bytes. If two files
    # have the same SHA-256 hash, their contents are (for practical purposes)
    # identical. We read in chunks so we don't load the whole file at once.
    hasher = hashlib.sha256()
    file.file.seek(0)
    while True:
        chunk = file.file.read(8192)
        if not chunk:
            break
        hasher.update(chunk)
    file.file.seek(0)
    return hasher.hexdigest()


def _is_valid_size(file: UploadFile) -> bool:
    file_size = _get_file_size_bytes(file)
    return MIN_FILE_SIZE_BYTES <= file_size <= MAX_FILE_SIZE_BYTES


def _is_valid_extension(file: UploadFile) -> bool:
    return _get_file_extension(file) in SUPPORTED_EXTENSIONS


def _is_not_duplicate(content_hash: str, existing_hashes: set[str]) -> bool:
    return content_hash not in existing_hashes


def validate_file(
    file: UploadFile, existing_hashes: set[str]
) -> tuple[bool, str | None, str | None]:
    """Validate an uploaded file.

    Returns (is_valid, error_message, content_hash).
    The content_hash is returned so the caller can store it without hashing twice.
    """
    if not _is_valid_extension(file):
        allowed = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        return False, f"Unsupported file type. Allowed: {allowed}", None

    if not _is_valid_size(file):
        return (
            False,
            f"File size must be between {MIN_FILE_SIZE_BYTES} and {MAX_FILE_SIZE_BYTES} bytes.",
            None,
        )

    content_hash = _hash_file(file)
    if not _is_not_duplicate(content_hash, existing_hashes):
        return False, "This file has already been uploaded.", content_hash

    return True, None, content_hash
