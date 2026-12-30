
import hashlib
import os
import uuid

from pathlib import Path
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.document import Document, DocumentChunk
from app.services.parser import extract_document
from app.services.chunker import create_document_chunks
from app.services.embedding import generate_embeddings


ALLOWED_TYPES = {"pdf", "docx", "txt"}


def process_document(db: Session, document: Document):
    try:
        pages = extract_document(
            document.file_path,
            document.file_type
        )

        chunks = create_document_chunks(pages)

        if not chunks:
            raise ValueError("No readable text found in document")

        texts = [chunk["text"] for chunk in chunks]
        embeddings = generate_embeddings(texts)

        for index, (chunk, embedding) in enumerate(
            zip(chunks, embeddings)
        ):
            db.add(
                DocumentChunk(
                    document_id=document.id,
                    chunk_text=chunk["text"],
                    chunk_index=index,
                    page_number=chunk["page_number"],
                    embedding=embedding
                )
            )

        document.status = "ready"
        db.commit()

    except Exception:
        db.rollback()

        document.status = "failed"
        db.commit()

        raise


def upload_document(db: Session, filename: str, content: bytes):
    extension = Path(filename).suffix.lower().lstrip(".")

    if extension not in ALLOWED_TYPES:
        raise ValueError("Only PDF, DOCX and TXT files are supported")

    if not content:
        raise ValueError("Empty file")

    file_hash = hashlib.sha256(content).hexdigest()

    existing = db.query(Document).filter(
        Document.file_hash == file_hash
    ).first()

    if existing:
        raise FileExistsError(
            f"Document already exists with ID {existing.id}"
        )

    os.makedirs(settings.storage_dir, exist_ok=True)

    safe_filename = f"{uuid.uuid4().hex}.{extension}"
    file_path = os.path.join(
        settings.storage_dir,
        safe_filename
    )

    with open(file_path, "wb") as file:
        file.write(content)

    document = Document(
        filename=Path(filename).name,
        file_hash=file_hash,
        file_path=file_path,
        file_type=extension,
        status="processing"
    )

    try:
        db.add(document)
        db.commit()
        db.refresh(document)

        process_document(db, document)

        db.refresh(document)
        return document

    except Exception:
        db.rollback()

        if os.path.exists(file_path):
            os.remove(file_path)

        raise


def delete_document(db: Session, document: Document):
    file_path = document.file_path

    db.delete(document)
    db.commit()

    if os.path.exists(file_path):
        os.remove(file_path)
