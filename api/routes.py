
import logging

from fastapi import APIRouter, Depends, HTTPException

from api.dependencies import get_rag_service, verify_api_key
from api.pii import redact_pii
from api.schemas import AskRequest, AskResponse, HealthResponse
from rag_lab.rag import RAGService

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health_check():
    return {"status": "ok"}


@router.post("/ask", response_model=AskResponse)
def ask_question(
    request: AskRequest,
    _: None = Depends(verify_api_key),
    rag_service: RAGService = Depends(get_rag_service),
):
    try:
        sanitized_question = redact_pii(request.question)
        result = rag_service.ask(sanitized_question)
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
