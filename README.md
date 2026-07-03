# Task Management System — Flask & FastAPI

The same backend application, implemented twice — once in **Flask** and once in
**FastAPI** — to demonstrate backend engineering fundamentals and the practical
differences between the two frameworks.

## Project Overview

**Domain:** Task Management System.

A team of users owns projects; projects contain tasks; tasks can be commented on,
tagged, assigned, prioritized, and tracked to completion.

**Entities:** `User`, `Project`, `Task`, `Comment`, `Tag` (+ `task_tags` join table).
Full schema in [`docs/database-design.md`](docs/database-design.md) and
[`docs/er-diagram.mermaid`](docs/er-diagram.mermaid).

Both apps share:
- The same domain model and relationships (SQLAlchemy)
- The same layered structure: routes → services → models → database
- The same JSON response envelope (`{success, message, data, meta}` / `{success, message, errors}`)
- A project report endpoint that aggregates tasks + comments (the "slow operation"),
  implemented synchronously in both, and **additionally asynchronously in FastAPI**
  (see [`docs/async-implementation-notes.md`](docs/async-implementation-notes.md))
- Environment-based configuration (no hardcoded secrets)
- Application + error logging
- A background task pattern for audit-log writes on create/update/delete

Repository layout:

```
backend-assessment/
├── flask-app/       # Flask implementation
├── fastapi-app/      # FastAPI implementation
├── docs/             # Architecture, DB design, async notes, comparison, ER diagram
└── README.md
```

## Setup Instructions

Requires **Python 3.10+**. Each app is independent with its own virtual environment
and `requirements.txt`.

### Flask app

```bash
cd flask-app
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then edit values as needed
```

### FastAPI app

```bash
cd fastapi-app
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then edit values as needed
```

Both `.env.example` files list the required variables — `SECRET_KEY`,
`DATABASE_URL`, `LOG_LEVEL`, and (Flask) `FLASK_ENV` / (FastAPI) `ENVIRONMENT`.
Neither app has any secret hardcoded in source; production deployments must
supply a non-SQLite `DATABASE_URL` (both apps refuse to start in production
config otherwise).

## Running the Application

### Flask

```bash
cd flask-app
python run.py
# or, for a production-style server:
gunicorn -w 4 -b 0.0.0.0:5000 "app:create_app()"
```
Runs on `http://localhost:5000`. Health check: `GET /health`.

### FastAPI

```bash
cd fastapi-app
uvicorn app.main:app --reload --port 8000
```
Runs on `http://localhost:8000`. Health check: `GET /health`.
Interactive API docs are auto-generated at `http://localhost:8000/docs`
(Swagger UI) and `http://localhost:8000/redoc`.

Both apps create their SQLite database tables automatically on startup
(`init_db()` / `create_all()`) — no separate migration step is required for
local development.

## Running Tests

### FastAPI

```bash
cd fastapi-app
pytest
```
Covers the API layer (`test_api.py`), async endpoints (`test_async.py`),
database layer (`test_database.py`), and service layer (`test_services.py`),
using `httpx` + `pytest-asyncio` with fixtures defined in `conftest.py`.
Configuration is in `pytest.ini` (`asyncio_mode = strict`).

### Flask

```bash
cd flask-app
pytest
```
The Flask test package (`tests/`) is scaffolded and uses the same
`TestingConfig` (in-memory SQLite) so tests never touch the dev/prod database.

## API Overview

All responses use a consistent envelope:
```json
// success
{ "success": true, "message": "...", "data": ..., "meta": { ... } }
// error
{ "success": false, "message": "...", "errors": { ... } }
```

| Resource | Endpoints (both frameworks, same paths) |
|---|---|
| Users | `POST /api/users`, `GET /api/users`, `GET /api/users/{id}`, `DELETE /api/users/{id}` |
| Projects | `POST /api/projects`, `GET /api/projects`, `GET /api/projects/{id}`, `PATCH /api/projects/{id}`, `DELETE /api/projects/{id}` |
| Tasks | `POST /api/tasks`, `GET /api/tasks`, `GET /api/tasks/{id}`, `PATCH /api/tasks/{id}`, `DELETE /api/tasks/{id}` |
| Comments | `POST /api/tasks/{task_id}/comments`, `GET /api/tasks/{task_id}/comments`, `DELETE /api/comments/{id}` |
| Reports | `GET /api/projects/{id}/report` (sync) |
| Async (FastAPI only) | `GET /api/async/projects/{id}/report`, plus async task CRUD under `/api/async/tasks` |

**Filtering + searching + pagination together** (the required "at least one
endpoint" — implemented identically in both apps):
```
GET /api/tasks?status=todo&priority=high&search=login&project_id=1&page=1&page_size=10
```
Returns paginated results with a `meta` block (`page`, `page_size`,
`total_items`, `total_pages`).

For full request/response schemas, run the FastAPI app and browse `/docs`, or
see the Pydantic schemas in `fastapi-app/app/schemas/` and the Marshmallow
schemas in `flask-app/app/validation/schemas.py`.

## Further Documentation

- [Architecture Documentation](docs/architecture.md) — system architecture, request flow, design decisions
- [Database Design](docs/database-design.md) — entities, relationships, constraints
- [Async Implementation Notes](docs/async-implementation-notes.md) — requirement 7 write-up
- [Flask vs FastAPI Comparison](docs/flask-vs-fastapi-comparison.md)
