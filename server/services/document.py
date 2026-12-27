from fastapi import HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from lib.chunk_embedding import chunk_document, embed_chunk
from lib.document_storage import (
    remove_stored_document,
    safe_stored_document_name,
    save_upload,
)
from lib.document_validation import validate_document
from lib.text_extraction import extract_text, strip_whitespace
from models import Chunk, Document


def summary(document: Document) -> dict:
    return {
        "id": document.id,
        "original_name": document.original_name,
        "nickname": document.nickname,
        "content_type": document.content_type,
        "size_bytes": document.size_bytes,
        "created_at": document.created_at.isoformat(),
        "text_length": len(document.text),
    }


async def _existing_hashes(db: AsyncSession) -> set[str]:
    """Load the content hashes already stored, so duplicates can be rejected."""
    result = await db.execute(
        select(Document.content_hash).where(Document.content_hash.is_not(None))
    )
    return set(result.scalars().all())


def _store_and_extract(
    upload: UploadFile, stored_name: str
) -> tuple[str, int]:
    """Save the upload to disk and extract its text, returning (text, size).

    If extraction fails, the saved document is removed so it isn't orphaned.
    """
    stored_path = save_upload(upload, stored_name)

    try:
        text = strip_whitespace(extract_text(stored_path))
    except Exception as exc:
        remove_stored_document(stored_name)
        raise HTTPException(status_code=400, detail=f"Could not extract text: {exc}")

    return text, stored_path.stat().st_size


async def add(
    upload: UploadFile, db: AsyncSession, nickname: str | None = None
) -> Document:
    """Validate document, save document metadata, lastly chunk & embed document for future RAG"""
    # Validate
    is_valid, error, content_hash = validate_document(upload, await _existing_hashes(db))
    if not is_valid:
        raise HTTPException(status_code=400, detail=error)

    # Save Document Metadata
    original_name = upload.filename or "upload"
    stored_name = safe_stored_document_name(original_name)
    text, size_bytes = _store_and_extract(upload, stored_name)

    document = Document(
        original_name=original_name,
        nickname=nickname,
        stored_name=stored_name,
        content_type=upload.content_type,
        size_bytes=size_bytes,
        content_hash=content_hash,
        text=text,
    )
    db.add(document)
    await db.flush()

    # Chunk & Embed
    embedded_chunks = [
        Chunk(
            document_id=document.id,
            char_offset=offset,
            text=chunk,
            embedding=embed_chunk(chunk),
        )
        for offset, chunk in chunk_document(text)
    ]
    db.add_all(embedded_chunks)

    # Save everything at once so we don't have orphaned chunks or document
    await db.commit()
    await db.refresh(document)

    return document


async def get_all(db: AsyncSession) -> list[Document]:
    """Return all documents, newest first."""
    result = await db.execute(select(Document).order_by(Document.created_at.desc()))
    return list(result.scalars().all())


async def get(db: AsyncSession, document_id: int) -> Document:
    """Return one document by id, or raise 404 if it does not exist."""
    document = await db.get(Document, document_id)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return document


async def delete(db: AsyncSession, document_id: int) -> dict:
    """Delete a document row and its stored original document."""
    document = await db.get(Document, document_id)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")

    await db.delete(document)
    # Only remove the stored document once the DB delete has actually committed.
    # If the commit raises, this function exits here and the document stays on disk.
    await db.commit()

    # Best-effort cleanup of the original document (never raises).
    remove_stored_document(document.stored_name)
    return {"deleted": True, "id": document_id}
