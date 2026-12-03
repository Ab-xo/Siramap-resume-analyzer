# Backend Architecture

## Overview

The backend is a Python monolith structured as a modular FastAPI application, designed to be split into independent services as the system scales. At MVP, all API modules run within a single FastAPI process. Workers run in separate Celery processes.

---

## Project Structure

```
apps/api/
├── app/
│   ├── main.py                  # FastAPI app init, middleware, router registration
│   ├── config.py                # Settings via pydantic-settings (env-driven)
│   ├── dependencies.py          # Shared FastAPI dependencies (auth, db session)
│   │
│   ├── api/                     # Route handlers (thin — delegate to services)
│   │   ├── v1/
│   │   │   ├── auth.py          # /auth/register, /auth/login, /auth/logout
│   │   │   ├── resumes.py       # /resumes upload, list, delete
│   │   │   ├── jobs.py          # /jobs create, get
│   │   │   ├── analyses.py      # /analyses create, get, list
│   │   │   └── users.py         # /users/me, /users/me/delete
│   │   └── health.py            # GET /health
│   │
│   ├── models/                  # SQLAlchemy ORM models
│   │   ├── user.py
│   │   ├── resume.py
│   │   ├── job_profile.py
│   │   ├── analysis.py
│   │   └── ...
│   │
│   ├── schemas/                 # Pydantic request/response schemas
│   │   ├── auth.py
│   │   ├── resume.py
│   │   ├── job.py
│   │   ├── analysis.py
│   │   └── ...
│   │
│   ├── services/                # Business logic layer
│   │   ├── auth_service.py
│   │   ├── resume_service.py
│   │   ├── job_service.py
│   │   ├── analysis_service.py
│   │   └── storage_service.py   # Object storage abstraction
│   │
│   ├── repositories/            # Database access layer (no logic, only queries)
│   │   ├── user_repository.py
│   │   ├── resume_repository.py
│   │   ├── job_repository.py
│   │   └── analysis_repository.py
│   │
│   ├── workers/                 # Celery task definitions
│   │   ├── celery_app.py        # Celery instance config
│   │   ├── parse_tasks.py       # resume parsing tasks
│   │   ├── ai_tasks.py          # LLM / embedding tasks
│   │   └── analysis_tasks.py   # matching + gap + recommendation tasks
│   │
│   ├── intelligence/            # AI pipeline components
│   │   ├── document_parser.py
│   │   ├── skill_normaliser.py
│   │   ├── llm_extractor.py
│   │   ├── embedding_engine.py
│   │   ├── matching_engine.py
│   │   ├── gap_analyser.py
│   │   └── recommendation_engine.py
│   │
│   └── core/                    # Shared utilities
│       ├── security.py          # JWT, password hashing
│       ├── logging.py           # Structured JSON logging setup
│       ├── exceptions.py        # Custom exception classes
│       └── middleware.py        # Request logging, error handling
│
├── migrations/                  # Alembic migration files
│   ├── env.py
│   └── versions/
│
├── tests/
│   ├── unit/
│   └── integration/
│
├── Dockerfile
├── pyproject.toml
└── alembic.ini
```

---

## Layered Architecture

The backend follows a strict three-layer separation:

```
HTTP Request
     ↓
┌─────────────────────────────────┐
│        API Layer (routes)       │  ← validates input, returns response
│     app/api/v1/*.py             │    delegates immediately to service
└──────────────┬──────────────────┘
               ↓
┌─────────────────────────────────┐
│      Service Layer              │  ← business logic, orchestration
│     app/services/*.py           │    calls repository + intelligence
└──────────────┬──────────────────┘
               ↓
┌─────────────────────────────────┐
│     Repository Layer            │  ← data access only, no logic
│     app/repositories/*.py       │    SQLAlchemy queries
└──────────────┬──────────────────┘
               ↓
          PostgreSQL
```

**Rules:**

- Routes never access the database directly
- Services never write raw SQL
- Repositories never contain business logic
- Intelligence components never make HTTP responses

---

## Authentication

JWT-based authentication:

```
POST /auth/register → create user → return access_token
POST /auth/login    → verify credentials → return access_token
DELETE /auth/logout → invalidate token (Redis blocklist)

All protected routes use:
  Depends(get_current_user) → verifies JWT → injects User model
```

Token strategy:

- Access token: short-lived (15 minutes), stored in memory on client
- Refresh token: longer-lived (7 days), HTTP-only cookie
- Token blocklist: Redis set (for logout / account deletion invalidation)

Password hashing: `bcrypt` via `passlib`

---

## Request Validation

All request bodies are Pydantic models. FastAPI enforces validation automatically.

```python
class CreateAnalysisRequest(BaseModel):
    resume_version_id: UUID
    job_profile_id: UUID

    model_config = ConfigDict(extra="forbid")  # reject unknown fields
```

Unknown fields are rejected. No raw dict processing in routes.

---

## Async Background Tasks

Celery is used for all heavy processing. The API never blocks on LLM calls or document processing.

```python
# In resume_service.py
async def upload_resume(file: UploadFile, user: User) -> ResumeVersion:
    # 1. Validate and store file
    file_key = await storage_service.upload(file)

    # 2. Create DB record
    resume_version = await resume_repo.create(file_key=file_key, user_id=user.id)

    # 3. Dispatch async task — returns immediately
    parse_resume.delay(str(resume_version.id))

    return resume_version  # status = "pending"
```

Task status is polled by the frontend via `GET /api/analyses/{id}/status`.

---

## Error Handling

Global exception handler in `middleware.py`:

```python
@app.exception_handler(AppException)
async def app_exception_handler(request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.code, "message": exc.message}
    )
```

Error codes follow a structured format:

- `AUTH_001` — invalid credentials
- `RESUME_001` — unsupported file type
- `ANALYSIS_001` — resume version not ready
- `AI_001` — LLM extraction failed after retries

Raw exceptions are never exposed to the client.

---

## Configuration

All configuration via environment variables, loaded through `pydantic-settings`:

```python
class Settings(BaseSettings):
    database_url: PostgresDsn
    redis_url: RedisDsn
    object_storage_endpoint: str
    object_storage_bucket: str
    openai_api_key: SecretStr
    jwt_secret: SecretStr
    jwt_access_token_expire_minutes: int = 15
    jwt_refresh_token_expire_days: int = 7
    max_upload_size_mb: int = 10
    celery_worker_concurrency: int = 4

    model_config = SettingsConfigDict(env_file=".env")
```

`SecretStr` fields never appear in logs or serialised output.

---

## Observability

Structured logging via `structlog`:

```python
logger.info(
    "analysis_completed",
    analysis_id=str(analysis_id),
    duration_ms=duration,
    gap_count=len(gaps),
    recommendation_count=len(recommendations)
)
```

Every log entry includes:

- `timestamp`, `level`, `event`
- `request_id` (injected by middleware)
- `user_id` (injected where available, hash-anonymised in logs)
- Never: email, resume content, PII

---

## Related Documents

- [`system-architecture.md`](./system-architecture.md) — overall system diagram
- [`ai-pipeline.md`](./ai-pipeline.md) — intelligence components detail
- [`database-design.md`](./database-design.md) — PostgreSQL, Alembic migrations
- [`infrastructure.md`](./infrastructure.md) — Dockerfile, Compose configuration
