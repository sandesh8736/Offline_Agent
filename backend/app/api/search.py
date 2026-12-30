
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.document import SearchRequest, SearchResult
from app.services.retrieval import search_documents

router = APIRouter(prefix="/search", tags=["Search"])


@router.post("/", response_model=list[SearchResult])
def search(
    request: SearchRequest,
    db: Session = Depends(get_db)
):
    try:
        return search_documents(
            db,
            request.query,
            request.top_k
        )

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
