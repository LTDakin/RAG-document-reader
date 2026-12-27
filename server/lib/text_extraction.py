from pathlib import Path

from docx import Document as DocxDocument
from pypdf import PdfReader

from lib.document_validation import SUPPORTED_EXTENSIONS


def extract_text(path: Path) -> str:
    """Extract plain text from a supported document.

    This reads the saved document from disk and returns its text content.
    The extraction method depends on the document's extension:
    - .txt: read as UTF-8 text
    - .pdf: extract text from each page with pypdf
    - .docx: extract paragraph text with python-docx
    """
    suffix = path.suffix.lower()

    if suffix == ".txt":
        # errors="replace" avoids crashing on odd characters; it inserts a
        # replacement marker instead.
        return path.read_text(encoding="utf-8", errors="replace")

    if suffix == ".pdf":
        reader = PdfReader(str(path))
        pages: list[str] = []
        for page in reader.pages:
            # extract_text() can return None for pages with no extractable text
            # (for example scanned/image-only pages).
            pages.append(page.extract_text() or "")
        return "\n".join(pages)

    if suffix == ".docx":
        doc = DocxDocument(str(path))
        return "\n".join(paragraph.text for paragraph in doc.paragraphs)

    raise ValueError(f"Unsupported document type: {suffix}")


def strip_whitespace(text: str) -> str:
    """Normalize extracted text a bit before storing it."""
    # Normalize Windows line endings and trim extra outer whitespace.
    return text.replace("\r\n", "\n").strip()
