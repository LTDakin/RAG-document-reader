from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from lib.embedding import embed_str
from models import Chunk, Document

### QUERY MATCHING
# cosine distance from pgvector: 0 identical -> 2 opposite.
# keep a chunk when 1 - distance/2 (similarity, 0-1) >= MIN_MATCH.
MIN_MATCH = 0.7
MAX_MATCHES = 3


async def get_answer(question: str, db: AsyncSession) -> dict:
    """Embed the question and return up to MAX_MATCHES document chunks above MIN_MATCH."""
    query_embedding = embed_str(question, query_prefix=True)
    distance = Chunk.embedding.cosine_distance(query_embedding)

    # Get nearest chunks in ascending order
    result = await db.execute(
        select(
            Chunk.text,
            Chunk.char_offset,
            Chunk.id,
            distance.label("distance"),
            Document.id.label("document_id"),
            Document.nickname,
            Document.original_name,
        )
        .join(Document, Chunk.document_id == Document.id)
        .order_by(distance)
        .limit(MAX_MATCHES)
    )

    # calculate similarity score and matches
    matches = []
    for row in result.all():
        score = 1.0 - (row.distance / 2.0)
        if score < MIN_MATCH:
            continue
        matches.append(
            {
                "chunk_id": row.id,
                "document_id": row.document_id,
                "document_name": row.nickname or row.original_name,
                "char_offset": row.char_offset,
                "text": row.text,
                "score": score,
            }
        )

    return {"query": question, "matches": matches}
