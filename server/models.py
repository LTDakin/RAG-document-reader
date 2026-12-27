from datetime import datetime, timezone

from pgvector.sqlalchemy import Vector
from sqlalchemy import DateTime, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.sql.schema import ForeignKey


class Base(DeclarativeBase):
    pass


class Document(Base):
    __tablename__ = "documents"
    """
    A document uploaded by the user.

    We store the original document on disk (see `stored_name`) and the extracted
    plain text in the database (`text`). Chunks/embeddings are derived from
    the text.
    """

    # Columns
    id: Mapped[int] = mapped_column(primary_key=True)
    original_name: Mapped[str]
    nickname: Mapped[str | None]
    stored_name: Mapped[str]
    content_type: Mapped[str | None]
    size_bytes: Mapped[int]
    content_hash: Mapped[str | None]
    text: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    chunks: Mapped[list["Chunk"]] = relationship(
        back_populates="document",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class Chunk(Base):
    __tablename__ = "chunks"
    """
    represents an embedded chunk of text with its vector
        id
        document_id -> FK relationship to the original document: cascade deleted
        index
        vector
    """
    # Must match the embedding model's output size (bge-base-en-v1.5 -> 768).
    VECTOR_DIMENSIONS = 768

    # Columns
    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[int] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"), index=True
    )
    char_offset: Mapped[int]
    text: Mapped[str] = mapped_column(Text)
    embedding = mapped_column(Vector(VECTOR_DIMENSIONS))

    # Relationships
    document: Mapped["Document"] = relationship(back_populates="chunks")
