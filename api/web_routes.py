import hmac
import logging
import secrets

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from api.config import PROJECT_ROOT
from api.dependencies import get_rag_service
from rag_lab.rag import RAGService


logger = logging.getLogger(__name__)

router = APIRouter()

templates = Jinja2Templates(
    directory=str(PROJECT_ROOT / "api" / "templates")
)


@router.get("/", response_class=HTMLResponse)
def knowledge_assistant(request: Request):
    csrf_token = request.session.get("csrf_token")

    if not csrf_token:
        csrf_token = secrets.token_urlsafe(32)
        request.session["csrf_token"] = csrf_token

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"csrf_token": csrf_token},
    )


@router.post("/ask-page", response_class=HTMLResponse)
def ask_page(
    request: Request,
    question: str = Form(...),
    csrf_token: str = Form(default=""),
    rag_service: RAGService = Depends(get_rag_service),
):
    session_token = request.session.get("csrf_token")

    if not session_token or not hmac.compare_digest(
        csrf_token,
        session_token,
    ):
        raise HTTPException(
            status_code=403,
            detail="Invalid or missing CSRF token.",
        )

    question = question.strip()

    if not question or len(question) > 1000:
        return templates.TemplateResponse(
            request=request,
            name="partials/answer.html",
            context={
                "error": "Enter a question containing between 1 and 1000 characters.",
                "answer": None,
                "citations": [],
            },
        )

    try:
        result = rag_service.ask(question)

        return templates.TemplateResponse(
            request=request,
            name="partials/answer.html",
            context={
                "answer": result["answer"],
                "citations": result["citations"],
                "error": None,
            },
        )

    except Exception:
        logger.exception("Failed to process Knowledge Assistant question")

        return templates.TemplateResponse(
            request=request,
            name="partials/answer.html",
            context={
                "error": "We could not process your question. Please try again.",
                "answer": None,
                "citations": [],
            },
        )