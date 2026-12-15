from functools import lru_cache

from api.config import settings
from rag_lab.rag import RAGService


@lru_cache(maxsize=1)
def get_rag_service() -> RAGService:
    return RAGService(
        vector_store_path=settings.resolved_vector_store_path,
        embed_url=f"{settings.ollama_base_url}/api/embed",
        chat_url=f"{settings.ollama_base_url}/api/chat",
        embed_model=settings.embed_model,
        chat_model=settings.chat_model,
    )
