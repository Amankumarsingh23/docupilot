from fastapi import APIRouter, HTTPException
from app.models.schemas import QueryRequest, QueryResponse
from app.services.rag_service import answer_query

router = APIRouter(prefix="/query", tags=["query"])


@router.post("/", response_model=QueryResponse)
def run_query(req: QueryRequest):
    """
    RAG query endpoint.
    Retrieves relevant document chunks and generates a grounded answer via Claude.
    """
    if not req.question.strip():
        raise HTTPException(400, "Question cannot be empty")
    if len(req.question) > 1000:
        raise HTTPException(400, "Question too long (max 1000 characters)")
    return answer_query(req)
