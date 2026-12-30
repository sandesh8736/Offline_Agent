
from datetime import datetime, timezone

from sqlalchemy import (
    String,
    Integer,
    DateTime,
    ForeignKey,
    Text
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from pgvector.sqlalchemy import Vector

from app.core.database import Base
from app.core.config import settings


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    filename: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    file_hash: Mapped[str] = mapped_column(
        String(64), unique=True, index=True
    )

    file_path: Mapped[str] = mapped_column(
        String(500), nullable=False
    )

    file_type: Mapped[str] = mapped_column(
        String(20), nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30), default="processing"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    chunks = relationship(
        "DocumentChunk",
        back_populates="document",
        cascade="all, delete-orphan"
    )


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    document_id: Mapped[int] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    chunk_text: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    chunk_index: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    page_number: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )

    embedding = mapped_column(
        Vector(settings.embedding_dimension),
        nullable=False
    )

    document = relationship(
        "Document",
        back_populates="chunks"
    )
