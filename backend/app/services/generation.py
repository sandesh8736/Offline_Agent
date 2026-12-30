import httpx

from app.core.config import settings


def generate_answer(question: str, context: str) -> str:
    prompt = f"""
You are a document question-answering assistant.

Answer the question using ONLY the provided context.
If the answer is not present in the context, say:
"I could not find this information in the uploaded documents."

Do not invent information.

Context:
{context}

Question:
{question}

Answer:
"""

    response = httpx.post(
        f"{settings.ollama_base_url}/api/generate",
        json={
            "model": settings.llm_model,
            "prompt": prompt,
            "stream": False
        },
        timeout=180
    )

    response.raise_for_status()

    return response.json()["response"].strip()