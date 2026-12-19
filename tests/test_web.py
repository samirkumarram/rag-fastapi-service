import re


def get_csrf_token(client):
    response = client.get("/")
    assert response.status_code == 200

    match = re.search(
        r'name="csrf_token"\s+value="([^"]+)"',
        response.text,
    )

    assert match is not None
    return match.group(1)


def test_knowledge_assistant_page(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Knowledge Assistant" in response.text
    assert 'name="csrf_token"' in response.text
    assert response.headers.get("content-security-policy")
    assert "session" in response.cookies


def test_static_css(client):
    response = client.get("/static/style.css")

    assert response.status_code == 200


def test_valid_csrf_submission(client):
    token = get_csrf_token(client)

    response = client.post(
        "/ask-page",
        data={
            "question": "How many paid leave days?",
            "csrf_token": token,
        },
    )

    assert response.status_code == 200
    assert "20 days of paid leave" in response.text
    assert "policy_01.txt" in response.text


def test_missing_csrf_token(client):
    response = client.post(
        "/ask-page",
        data={"question": "How many paid leave days?"},
    )

    assert response.status_code == 403


def test_invalid_csrf_token(client):
    get_csrf_token(client)

    response = client.post(
        "/ask-page",
        data={
            "question": "How many paid leave days?",
            "csrf_token": "invalid-token",
        },
    )

    assert response.status_code == 403


def test_html_in_answer_is_escaped(client, fake_rag_service):
    fake_rag_service.ask = lambda question: {
        "answer": "<script>alert('test')</script>",
        "citations": [{"source": "policy_01.txt"}],
    }

    token = get_csrf_token(client)

    response = client.post(
        "/ask-page",
        data={
            "question": "Test HTML escaping",
            "csrf_token": token,
        },
    )

    assert response.status_code == 200
    assert "&lt;script&gt;" in response.text
    assert "<script>" not in response.text


def test_rag_failure_returns_error_fragment(client, fake_rag_service):
    fake_rag_service.should_fail = True

    token = get_csrf_token(client)

    response = client.post(
        "/ask-page",
        data={
            "question": "How many paid leave days?",
            "csrf_token": token,
        },
    )

    assert response.status_code == 200
    assert "We could not process your question" in response.text
    assert "role=\"alert\"" in response.text