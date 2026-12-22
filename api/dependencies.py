import secrets
from functools import lru_cache

from fastapi import Header, HTTPException

from api.config import settings
from rag_lab.rag import RAGService


def verify_api_key(x_api_key: str = Header(default="")) -> None:
    if not secrets.compare_digest(x_api_key, settings.api_key):
        raise HTTPException(
            status_code=401,
            detail={
                "code": "INVALID_API_KEY",
                "message": "Invalid or missing API key.",
            },
        )


@lru_cache(maxsize=1)
def get_rag_service() -> RAGService:
    return RAGService(
        vector_store_path=settings.resolved_vector_store_path,
        embed_url=f"{settings.ollama_base_url}/api/embed",
        chat_url=f"{settings.ollama_base_url}/api/chat",
        embed_model=settings.embed_model,
        chat_model=settings.chat_model,
    )