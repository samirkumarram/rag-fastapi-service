from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware

from api.config import settings
from api.logging_config import configure_logging
from api.middleware import request_id_middleware
from api.routes import router
from api.exceptions import register_exception_handlers

from fastapi.staticfiles import StaticFiles
from api.web_routes import router as web_router

from api.config import PROJECT_ROOT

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

app.mount(
    "/static",
    StaticFiles(directory=str(PROJECT_ROOT / "api" / "static")),
    name="static",
)

# Signed session cookie for CSRF protection.
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.session_secret_key,
    same_site="lax",
    https_only=not is_development,
)

register_exception_handlers(app)

app.middleware("http")(request_id_middleware)


@app.middleware("http")
async def security_headers_middleware(request, call_next):
    response = await call_next(request)

    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self'; "
        "img-src 'self' data:; "
        "connect-src 'self'; "
        "form-action 'self'; "
        "base-uri 'self'; "
        "frame-ancestors 'none'"
    )

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

    return response

app.include_router(router)
app.include_router(web_router)