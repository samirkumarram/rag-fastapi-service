from fastapi import FastAPI

from api.config import settings
from api.logging_config import configure_logging
from api.middleware import request_id_middleware
from api.routes import router

from api.exceptions import register_exception_handlers

configure_logging(settings.log_level)

is_development = settings.environment.lower() == "development"

app = FastAPI(
    title="RAG FastAPI Service",
    description="A Retrieval-Augmented Generation API powered by Ollama.",
    version="1.0.0",
    docs_url="/docs" if is_development else None,
    redoc_url="/redoc" if is_development else None,
    openapi_url="/openapi.json" if is_development else None,
)

register_exception_handlers(app)

app.middleware("http")(request_id_middleware)

app.include_router(router)