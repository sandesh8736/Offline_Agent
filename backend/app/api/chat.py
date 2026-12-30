
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.document import AskRequest, AskResponse, SourceDocument
from app.services.retrieval import search_documents
from app.services.generation import generate_answer

router = APIRouter()


@router.post("/ask", response_model=AskResponse)
def ask_question(
    request: AskRequest,
    db: Session = Depends(get_db)
):
    try:
        # Step 1: Retrieve relevant chunks
        results = search_documents(
            db=db,
            query=request.question,
            top_k=request.top_k
        )

        if not results:
            return AskResponse(
                question=request.question,
                answer="I could not find relevant information in the uploaded documents.",
                sources=[]
            )

        # Step 2: Prepare context
        context = "\n\n".join(
            [
                f"Document: {item['filename']}\n"
                f"Page: {item['page_number']}\n"
                f"Content: {item['chunk_text']}"
                for item in results
            ]
        )

        # Step 3: Generate answer
        answer = generate_answer(
            question=request.question,
            context=context
        )

        # Step 4: Prepare sources
        sources = [
            SourceDocument(
                document_id=item["document_id"],
                filename=item["filename"],
                page_number=item["page_number"],
                similarity=item["similarity"]
            )
            for item in results
        ]

        return AskResponse(
            question=request.question,
            answer=answer,
            sources=sources
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
