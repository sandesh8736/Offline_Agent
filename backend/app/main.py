
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import text

from app.core.database import engine, Base
from app.models import Document, DocumentChunk

from app.api.documents import router as document_router
from app.api.search import router as search_router
from app.api.chat import router as chat_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure pgvector is installed in this database
    with engine.begin() as connection:
        connection.execute(
            text("CREATE EXTENSION IF NOT EXISTS vector")
        )

    # Create initial tables
    Base.metadata.create_all(bind=engine)

    yield

    engine.dispose()


app = FastAPI(
    title="Offline Document Intelligence Agent",
    description="Local-first document management and semantic search API",
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(
    document_router,
    prefix="/api/v1"
)

app.include_router(
    search_router,
    prefix="/api/v1"
)

app.include_router(
    chat_router,
    prefix="/api/v1",
    tags=["Chat"]
)


@app.get("/")
def root():
    return {
        "message": "Offline Document Intelligence Agent API",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
