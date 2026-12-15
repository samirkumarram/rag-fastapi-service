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