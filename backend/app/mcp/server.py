import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Offline Document Intelligence")

API_BASE_URL = "http://127.0.0.1:8000/api/v1"


@mcp.tool()
def search_documents(query: str, top_k: int = 5) -> str:
    """Search uploaded documents and return relevant text chunks."""

    response = httpx.post(
        f"{API_BASE_URL}/search/",
        json={"query": query, "top_k": top_k},
        timeout=120
    )
    response.raise_for_status()
    return response.text


@mcp.tool()
def ask_documents(question: str, top_k: int = 5) -> str:
    """Answer a question using information from uploaded documents."""

    response = httpx.post(
        f"{API_BASE_URL}/ask",
        json={"question": question, "top_k": top_k},
        timeout=180
    )
    response.raise_for_status()
    return response.text


@mcp.tool()
def list_documents() -> str:
    """List all uploaded documents."""

    response = httpx.get(
        f"{API_BASE_URL}/documents/",
        timeout=30
    )
    response.raise_for_status()
    return response.text


if __name__ == "__main__":
    mcp.run(transport="stdio")