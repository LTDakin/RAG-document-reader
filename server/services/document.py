from fastapi import HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from lib.chunk_embedding import chunk_document, embed_chunk
from lib.file_storage import remove_stored_file, safe_stored_filename, save_upload
from lib.file_validation import validate_file
from lib.text_extraction import extract_text, strip_whitespace
from models import Chunk, Document


def summary(document: Document) -> dict:
    return {
        "id": document.id,
        "original_filename": document.original_filename,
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


def _store_and_extract(file: UploadFile, stored_filename: str) -> tuple[str, int]:
    """Save the upload to disk and extract its text, returning (text, size).

    If extraction fails, the saved file is removed so it isn't orphaned.
    """
    stored_path = save_upload(file, stored_filename)

    try:
        text = strip_whitespace(extract_text(stored_path))
    except Exception as exc:
        remove_stored_file(stored_filename)
        raise HTTPException(status_code=400, detail=f"Could not extract text: {exc}")

    return text, stored_path.stat().st_size


async def add(
    file: UploadFile, db: AsyncSession, nickname: str | None = None
) -> Document:
    """Validate, save, extract, and store an uploaded document."""
    is_valid, error, content_hash = validate_file(file, await _existing_hashes(db))
    if not is_valid:
        # 400 means the client sent something we can't accept.
        raise HTTPException(status_code=400, detail=error)

    original_filename = file.filename or "upload"
    stored_filename = safe_stored_filename(original_filename)
    text, size_bytes = _store_and_extract(file, stored_filename)

    document = Document(
        original_filename=original_filename,
        nickname=nickname,
        stored_filename=stored_filename,
        content_type=file.content_type,
        size_bytes=size_bytes,
        content_hash=content_hash,
        text=text,
    )
    db.add(document)

    chunks = chunk_document(text)
    embedded_chunks = []
    for offset, chunk in chunks:
        vector = embed_chunk(chunk)
        embedded_chunks.append(
            Chunk(
                document_id=document.id,
                char_offset=offset,
                text=chunk,
                embedding=vector,
            )
        )

    db.add_all(embedded_chunks)
    await db.commit()
    await db.refresh(document)
    await db.refresh(chunks)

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
    """Delete a document row and its stored original file."""
    document = await db.get(Document, document_id)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")

    await db.delete(document)
    # Only remove the file once the DB delete has actually committed. If the
    # commit raises, this function exits here and the file stays on disk.
    await db.commit()

    # Best-effort cleanup of the original file (never raises).
    remove_stored_file(document.stored_filename)
    return {"deleted": True, "id": document_id}
