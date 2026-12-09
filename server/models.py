from pgvector.sqlalchemy import Vector
from sqlalchemy import Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.sql.schema import ForeignKey


class Base(DeclarativeBase):
    pass


class Document(Base):
    __tablename__ = "documents"
    """
    represent its plain unembedded text as well as other metadata
        id <- chunks will FK map to their original document
        source
        disk_size_MB (int in MB)
        text
    """

    # Columns
    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str]
    disk_size_MB: Mapped[int]
    text: Mapped[str] = mapped_column(Text)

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
    VECTOR_DIMENSIONS = 1536

    # Columns
    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[int] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"), index=True
    )
    index: Mapped[int]
    embedding = mapped_column(Vector(VECTOR_DIMENSIONS))

    # Relationships
    document: Mapped["Document"] = relationship(back_populates="chunks")
