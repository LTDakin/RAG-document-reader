import logging
import shutil
import uuid
from pathlib import Path

from fastapi import UploadFile

from config import settings

_logger = logging.getLogger(__name__)


def safe_stored_document_name(original_name: str) -> str:
    """Build a safe on-disk name from the original document name's extension.

    The user-provided name is never used as a path; only its suffix
    (lowercased) is kept. A random name keeps uploads from colliding or
    overwriting each other.
    """
    suffix = Path(original_name).suffix.lower()
    return f"{uuid.uuid4()}{suffix}"


def save_upload(document: UploadFile, stored_name: str) -> Path:
    """Stream an uploaded document to the upload directory and return its path.

    Copies in chunks so the whole document is not held in memory at once.
    Always closes the upload, even if writing fails.
    """
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    stored_path = settings.upload_dir / stored_name

    try:
        with stored_path.open("wb") as out:
            shutil.copyfileobj(document.file, out)
    finally:
        document.close()

    return stored_path


def remove_stored_document(stored_name: str) -> None:
    """Delete a stored original document from the upload directory, if it exists.

    Missing documents are ignored. Any other filesystem error is logged rather
    than raised: callers only call this after a DB change has already
    committed, so a disk failure must not turn a successful operation into
    an error response (the document is left orphaned instead, to clean up later).
    """
    try:
        (settings.upload_dir / stored_name).unlink(missing_ok=True)
    except OSError:
        _logger.exception("Could not remove stored document %r", stored_name)
