# RAG FastAPI Service

A Retrieval-Augmented Generation (RAG) API built with **FastAPI** and **Ollama**. The service retrieves relevant information from a local JSON vector store and uses an LLM to generate answers with source citations.

## 1. Project Overview

This project exposes the existing RAG functionality through REST API endpoints.

Main capabilities:

- Ask questions against existing policy documents.
- Retrieve relevant document chunks from a vector store.
- Generate answers using an Ollama language model.
- Return source citations with answers.
- Validate API requests using Pydantic.
- Generate unique request IDs for HTTP requests.
- Return standardized error responses.
- Log application events in JSON format.
- Run automated API tests using pytest.
- Scan for hardcoded secrets using Gitleaks and pre-commit.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12+ | Programming language |
| FastAPI | REST API framework |
| Pydantic | Request validation |
| Pydantic Settings | Environment configuration |
| Ollama | Local LLM and embedding models |
| HTTPX | HTTP communication |
| pytest | Automated testing |
| pre-commit | Git commit hooks |
| Gitleaks | Secret detection |

## 3. Project Structure

```text
rag-fastapi-service/
│
├── api/
│   ├── __init__.py
│   ├── config.py
│   ├── dependencies.py
│   ├── exceptions.py
│   ├── logging_config.py
│   ├── main.py
│   ├── middleware.py
│   ├── routes.py
│   ├── web_routes.py
│   ├── schemas.py
│   ├── static/
│   │   ├── htmx.min.js
│   │   └── style.css
│   └── templates/
│       ├── index.html
│       └── partials/
│           └── answer.html
│
├── rag_lab/
│   ├── documents/
│   ├── chunks/
│   ├── embeddings/
│   ├── vector_db/
│   ├── results/
│   ├── chunking.py
│   ├── rag.py
│   ├── retrieval.py
│   └── vector_store.py
│
├── tests/
│   ├── conftest.py
│   ├── test_api.py
│   └── test_web.py
│
├── src/
├── .env.example
├── .gitignore
├── .pre-commit-config.yaml
├── pyproject.toml
├── uv.lock
└── README.md
```

### Important directories and files

**api/** – Contains the FastAPI application, configuration, routes, middleware, schemas, and exception handling.

**rag_lab/** – Contains the existing RAG implementation, policy documents, embeddings, and JSON vector stores.

**tests/** – Contains automated API tests using pytest and a fake RAG service.

**api/main.py** – Creates the FastAPI application and registers routes, middleware, and exception handlers.

**api/config.py** – Loads application settings from environment variables.

**api/routes.py** – Defines `/health` and `/ask` endpoints.

**api/dependencies.py** – Initializes and provides the reusable RAG service.

**api/rag.py** – The reusable RAG implementation is located in `rag_lab/rag.py`.

## 4. Prerequisites

Install or configure:

- Python 3.12 or higher
- uv
- Ollama

Pull the required Ollama models:

```bash
ollama pull nomic-embed-text
ollama pull qwen3.5:2b
```

Make sure the Ollama service is running.

## 5. Installation and Setup

Clone the repository:

```bash
git clone https://github.com/samirkumarram/rag-fastapi-service.git
cd rag-fastapi-service
```

Install project dependencies:

```bash
uv sync --dev
```

Create your local environment file:

```bash
cp .env.example .env
```

The `.env` file contains the application configuration.

### Environment Variables

| Variable | Description |
|---|---|
| OLLAMA_BASE_URL | Ollama API base URL |
| EMBED_MODEL | Embedding model name |
| CHAT_MODEL | Chat model name |
| VECTOR_STORE_PATH | Path to the JSON vector store |
| ENVIRONMENT | Application environment |
| LOG_LEVEL | Logging level |

Example configuration:

```dotenv
OLLAMA_BASE_URL=http://localhost:11434
EMBED_MODEL=nomic-embed-text
CHAT_MODEL=qwen3.5:2b
VECTOR_STORE_PATH=rag_lab/vector_db/fixed_size.json
ENVIRONMENT=development
LOG_LEVEL=INFO
```

The `.env` file is excluded from Git to avoid committing local configuration and secrets.

## 6. Running the Application

Start the FastAPI server:

```bash
uv run uvicorn api.main:app --reload --no-access-log
```

The API will be available at:

```text
http://localhost:8000
```

Interactive API documentation is enabled in development:

```text
http://localhost:8000/docs
```

## 7. API Endpoints

### GET /health

Checks whether the API is running.

Example:

```bash
curl http://localhost:8000/health
```

Response:

```json
{
  "status": "ok"
}
```

### POST /ask

Accepts a question and returns an answer with citations.

Example:

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "How many paid leave days do employees receive annually?"}'
```

Example response:

```json
{
  "answer": "Employees receive 20 days of paid leave annually.",
  "citations": [
    {"source": "policy_01.txt"},
    {"source": "policy_05.txt"},
    {"source": "policy_20.txt"}
  ]
}
```

## 8. Error Handling

The API uses standardized error responses.

| Scenario | HTTP Status |
|---|---:|
| Invalid request | 422 |
| Unknown endpoint | 404 |
| RAG service unavailable | 503 |
| Unexpected application error | 500 |

Example error response:

```json
{
  "error": {
    "code": "RAG_SERVICE_ERROR",
    "message": "Unable to process your question right now.",
    "request_id": "request-uuid"
  }
}
```

Internal exception details are logged on the server and are not exposed in API error responses.

## 9. Logging and Request Tracking

The application generates a unique UUID request ID for each HTTP request.

Application logs use JSON format and include:

- Timestamp
- Log level
- Logger name
- Message
- Request ID
- HTTP method
- Request path
- Response status code, when available

The request ID is also returned in the `X-Request-ID` response header.

## 10. Running Automated Tests

Run all tests:

```bash
uv run pytest -v
```

The test suite covers:

- Health endpoint.
- Successful question submission.
- Blank question validation.
- Unknown endpoint handling.
- RAG service failure handling.

The tests use a fake RAG service, so they do not require live Ollama requests.

## 11. Gitleaks and Pre-commit

This project uses Gitleaks to detect hardcoded secrets before Git commits.

Install the Git hook:

```bash
uv run pre-commit install
```

Run all configured hooks against tracked files:

```bash
uv run pre-commit run --all-files
```

The Gitleaks hook also runs automatically before each Git commit.

## 12. Application Flow

```text
Client
  |
  v
FastAPI Application
  |
  v
Request ID Middleware
  |
  v
API Route (/ask)
  |
  v
Request Validation
  |
  v
RAG Service
  |
  +----> Embedding Model (Ollama)
  |
  +----> JSON Vector Store
  |
  +----> Retrieve Relevant Chunks
  |
  +----> Chat Model (Ollama)
  |
  v
Answer + Citations
  |
  v
Client Response
```

## 13. Development Notes

- The existing RAG implementation is reused rather than rewritten.
- The vector store is maintained as JSON files.
- The RAG service is initialized once and reused.
- Automated tests isolate the API from external Ollama dependencies.
- Interactive API documentation is enabled only in development.

## 14. Knowledge Assistant Web Interface

The project provides a browser-based Knowledge Assistant built on the existing RAG service.

### Features

- Submit questions through an HTML form.
- Use HTMX to update answers without a full-page reload.
- Display generated answers and source citations.
- Show a loading indicator while processing.
- Display user-friendly error messages.
- Validate questions in the browser and on the server.

### Technologies

| Technology | Purpose |
|---|---|
| Jinja2 | Render HTML templates with automatic escaping |
| HTMX | Submit asynchronous form requests and update HTML fragments |
| python-multipart | Process HTML form submissions |
| itsdangerous | Support signed session cookies |

### Security

- CSRF tokens protect form submissions.
- Session cookies are signed using the configured session secret.
- Content Security Policy restricts resource loading.
- Jinja2 autoescaping prevents HTML injection.
- Internal RAG exceptions are logged but not exposed to users.

### Accessibility and User Experience

- Form fields have associated labels.
- Keyboard navigation and visible focus indicators are supported.
- Loading status uses an accessible status element.
- Error messages use an alert role.
- The interface provides readable text and responsive styling.

### Running the Knowledge Assistant

Start the application:

  uv run uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

Open in your browser:

  http://localhost:8000/

### Web Interface Tests

Run:

  uv run pytest -q

The web tests cover page rendering, static CSS, CSRF validation, answer and citation rendering, HTML escaping, and RAG failure handling.

---