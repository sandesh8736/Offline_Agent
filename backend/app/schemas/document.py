
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class DocumentResponse(BaseModel):
    id: int
    filename: str
    file_type: str
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


class SearchResult(BaseModel):
    document_id: int
    filename: str
    chunk_text: str
    page_number: int | None
    similarity: float

class AskRequest(BaseModel):
    question: str
    top_k: int = 5


class SourceDocument(BaseModel):
    document_id: int
    filename: str
    page_number: int | None
    similarity: float


class AskResponse(BaseModel):
    question: str
    answer: str
    sources: list[SourceDocument]
