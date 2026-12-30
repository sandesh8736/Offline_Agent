
from app.core.config import settings


def split_text(text: str):
    size = settings.chunk_size
    overlap = settings.chunk_overlap

    if overlap >= size:
        raise ValueError("Chunk overlap must be smaller than chunk size")

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + size, len(text))

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end == len(text):
            break

        start = end - overlap

    return chunks


def create_document_chunks(pages):
    result = []

    for page in pages:
        chunks = split_text(page["text"])

        for chunk in chunks:
            result.append({
                "text": chunk,
                "page_number": page["page_number"]
            })

    return result
