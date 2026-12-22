import pytest
from fastapi.testclient import TestClient

from api.config import settings
from api.dependencies import get_rag_service
from api.main import app


class FakeRAGService:
    def __init__(self):
        self.should_fail = False
        self.last_question = None

    def ask(self, question: str):
        self.last_question = question

        if self.should_fail:
            raise RuntimeError("Simulated Ollama failure")

        return {
            "answer": "Employees receive 20 days of paid leave annually.",
            "citations": [
                {"source": "policy_01.txt"},
            ],
        }

@pytest.fixture
def fake_rag_service():
    return FakeRAGService()

@pytest.fixture
def client(fake_rag_service):
    app.dependency_overrides[get_rag_service] = (
        lambda: fake_rag_service
    )

    with TestClient(app, raise_server_exceptions=False, headers={"X-API-Key": settings.api_key}) as test_client:
        yield test_client

    app.dependency_overrides.clear()