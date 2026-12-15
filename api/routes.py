import logging

from fastapi import APIRouter, Depends, HTTPException

from api.dependencies import get_rag_service
from api.schemas import AskRequest, AskResponse, HealthResponse
from rag_lab.rag import RAGService

logger = logging.getLogger(__name__)

router = APIRouter() # Keeps the API endpoints in a separate module rather than putting everything in main.py.


@router.get("/health", response_model=HealthResponse)
def health_check():
    return {"status": "ok"}


@router.post("/ask", response_model=AskResponse)
def ask_question(
    request: AskRequest,
    rag_service: RAGService = Depends(get_rag_service),
):
    try:
        result = rag_service.ask(request.question)
        return result

    except Exception:
        logger.exception("Failed to process RAG question")
        raise HTTPException(
            status_code=503,
            detail={
                "code": "RAG_SERVICE_ERROR",
                "message": "Unable to process your question right now.",
            },
        )