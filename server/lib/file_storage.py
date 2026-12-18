import logging
import shutil
import uuid
from pathlib import Path

from fastapi import UploadFile

from config import settings

_logger = logging.getLogger(__name__)


def safe_stored_filename(original_filename: str) -> str:
    """Build a safe on-disk name from the original filename's extension.

    The user-provided filename is never used as a path; only its suffix
    (lowercased) is kept. A random name keeps uploads from colliding or
    overwriting each other.
    """
    suffix = Path(original_filename).suffix.lower()
    return f"{uuid.uuid4()}{suffix}"


def save_upload(file: UploadFile, stored_filename: str) -> Path:
    """Stream an uploaded file to the upload directory and return its path.

    Copies in chunks so the whole file is not held in memory at once.
    Always closes the upload, even if writing fails.
    """
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    stored_path = settings.upload_dir / stored_filename

    try:
        with stored_path.open("wb") as out:
            shutil.copyfileobj(file.file, out)
    finally:
        file.close()

    return stored_path


def remove_stored_file(stored_filename: str) -> None:
    """Delete a stored original file from the upload directory, if it exists.

    Missing files are ignored. Any other filesystem error is logged rather
    than raised: callers only call this after a DB change has already
    committed, so a disk failure must not turn a successful operation into
    an error response (the file is left orphaned instead, to clean up later).
    """
    try:
        (settings.upload_dir / stored_filename).unlink(missing_ok=True)
    except OSError:
        _logger.exception("Could not remove stored file %r", stored_filename)
