
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.document import Document, DocumentChunk
from app.services.embedding import generate_query_embedding


def search_documents(
    db: Session,
    query: str,
    top_k: int = 5
):
    if not query.strip():
        raise ValueError("Search query cannot be empty")

    if not 1 <= top_k <= 20:
        raise ValueError("top_k must be between 1 and 20")

    query_embedding = generate_query_embedding(query)

    distance = DocumentChunk.embedding.cosine_distance(
        query_embedding
    )

    statement = (
        select(DocumentChunk, Document, distance.label("distance"))
        .join(
            Document,
            DocumentChunk.document_id == Document.id
        )
        .where(Document.status == "ready")
        .order_by(distance)
        .limit(top_k)
    )

    results = db.execute(statement).all()

    return [
        {
            "document_id": document.id,
            "filename": document.filename,
            "chunk_text": chunk.chunk_text,
            "page_number": chunk.page_number,
            "similarity": round(1 - float(distance_value), 4)
        }
        for chunk, document, distance_value in results
    ]
