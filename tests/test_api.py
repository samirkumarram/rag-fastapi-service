def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ask_success(client):
    response = client.post(
        "/ask",
        json={"question": "How many paid leave days?"},
    )

    assert response.status_code == 200
    assert response.json()["answer"] == (
        "Employees receive 20 days of paid leave annually."
    )
    assert len(response.json()["citations"]) == 1
    assert response.headers.get("X-Request-ID")


def test_blank_question(client):
    response = client.post(
        "/ask",
        json={"question": "   "},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_unknown_endpoint(client):
    response = client.get("/unknown")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "HTTP_ERROR"


def test_rag_service_failure(client, fake_rag_service):
    fake_rag_service.should_fail = True

    response = client.post(
        "/ask",
        json={"question": "How many paid leave days?"},
    )

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "RAG_SERVICE_ERROR"
    assert "Traceback" not in response.text

def test_pii_is_redacted_before_rag(client, fake_rag_service):
    response = client.post(
        "/ask",
        json={
            "question": "Contact samir@example.com or call 9876543210"
        },
    )

    assert response.status_code == 200
    assert "[REDACTED]" in fake_rag_service.last_question
    assert "samir@example.com" not in fake_rag_service.last_question
    assert "9876543210" not in fake_rag_service.last_question

def test_ask_without_api_key():
    from fastapi.testclient import TestClient
    from api.main import app

    response = TestClient(app).post(
        "/ask",
        json={"question": "How many paid leave days?"},
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_API_KEY"


def test_ask_with_invalid_api_key():
    from fastapi.testclient import TestClient
    from api.main import app

    response = TestClient(
        app,
        headers={"X-API-Key": "invalid-key"},
    ).post(
        "/ask",
        json={"question": "How many paid leave days?"},
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_API_KEY"
