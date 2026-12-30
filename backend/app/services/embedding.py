
import httpx

from app.core.config import settings


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    url = f"{settings.ollama_base_url}/api/embed"

    response = httpx.post(
        url,
        json={
            "model": settings.embedding_model,
            "input": texts
        },
        timeout=180
    )

    response.raise_for_status()

    embeddings = response.json()["embeddings"]

    for embedding in embeddings:
        if len(embedding) != settings.embedding_dimension:
            raise ValueError(
                f"Expected {settings.embedding_dimension} dimensions, "
                f"received {len(embedding)}"
            )

    return embeddings


def generate_query_embedding(query: str) -> list[float]:
    return generate_embeddings([query])[0]
