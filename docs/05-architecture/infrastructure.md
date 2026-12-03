# Infrastructure

## Overview

SiraMap's infrastructure is fully containerised. Every environment — local development, staging, production — runs the same services with environment-specific configuration injected via environment variables.

---

## Local Development Stack

All services run via Docker Compose. A single command starts the full environment:

```bash
docker-compose up
```

### `docker-compose.yml`

```yaml
version: "3.9"

services:
  frontend:
    build:
      context: ./apps/web
      dockerfile: Dockerfile.dev
    ports:
      - "3000:3000"
    volumes:
      - ./apps/web:/app
      - /app/node_modules
    environment:
      - NEXT_PUBLIC_API_URL=http://localhost:8000
    depends_on:
      - api

  api:
    build:
      context: ./apps/api
      dockerfile: Dockerfile.dev
    ports:
      - "8000:8000"
    volumes:
      - ./apps/api:/app
    env_file:
      - .env
    depends_on:
      - postgres
      - redis
      - minio
    command: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

  worker:
    build:
      context: ./apps/api
      dockerfile: Dockerfile.dev
    volumes:
      - ./apps/api:/app
    env_file:
      - .env
    depends_on:
      - redis
      - postgres
    command: celery -A app.workers.celery_app worker --loglevel=info --concurrency=4

  postgres:
    image: pgvector/pgvector:pg15
    ports:
      - "5432:5432"
    environment:
      POSTGRES_DB: siramap
      POSTGRES_USER: siramap
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  minio:
    image: minio/minio
    ports:
      - "9000:9000"
      - "9001:9001"
    environment:
      MINIO_ROOT_USER: ${MINIO_ROOT_USER}
      MINIO_ROOT_PASSWORD: ${MINIO_ROOT_PASSWORD}
    volumes:
      - minio_data:/data
    command: server /data --console-address ":9001"

volumes:
  postgres_data:
  redis_data:
  minio_data:
```

---

## Environment Variables

All environment-specific configuration lives in `.env` (never committed to git).

`.env.example` (committed to git — template with no secrets):

```bash
# Database
DATABASE_URL=postgresql+asyncpg://siramap:password@postgres:5432/siramap
POSTGRES_PASSWORD=change_me_local

# Redis
REDIS_URL=redis://redis:6379/0

# Object Storage (MinIO local / S3 production)
OBJECT_STORAGE_ENDPOINT=http://minio:9000
OBJECT_STORAGE_BUCKET=siramap-resumes
OBJECT_STORAGE_ACCESS_KEY=change_me_local
OBJECT_STORAGE_SECRET_KEY=change_me_local

# AI
OPENAI_API_KEY=sk-...

# Auth
JWT_SECRET=change_me_local_very_long_random_string
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=15
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

# App
ENVIRONMENT=development
LOG_LEVEL=debug
MAX_UPLOAD_SIZE_MB=10
```

---

## Dockerfiles

### API — Production

```dockerfile
# apps/api/Dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install system deps for PDF/OCR processing
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml .
RUN pip install --no-cache-dir -e ".[prod]"

COPY app/ ./app/
COPY migrations/ ./migrations/
COPY alembic.ini .

# Run migrations then start server
CMD alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Frontend — Production

```dockerfile
# apps/web/Dockerfile
FROM node:20-alpine AS builder

WORKDIR /app
COPY package.json pnpm-lock.yaml ./
RUN corepack enable && pnpm install --frozen-lockfile

COPY . .
RUN pnpm build

FROM node:20-alpine AS runner
WORKDIR /app
COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static
COPY --from=builder /app/public ./public

EXPOSE 3000
CMD ["node", "server.js"]
```

---

## Cloud Architecture

Production deployment target (Phase 8):

```
                    Cloudflare
                    (DNS + WAF + CDN)
                         │
              ┌──────────┴──────────┐
              │                     │
     ┌────────▼────────┐   ┌────────▼────────┐
     │  Next.js App    │   │  FastAPI API     │
     │  (Vercel or     │   │  (fly.io or      │
     │   self-hosted)  │   │   Railway or     │
     │                 │   │   EC2 + ALB)     │
     └─────────────────┘   └────────┬─────────┘
                                    │
                     ┌──────────────┼──────────────┐
                     │              │              │
             ┌───────▼──────┐ ┌─────▼──────┐ ┌────▼──────────┐
             │  PostgreSQL  │ │   Redis    │ │ Object Storage│
             │  (Supabase   │ │ (Upstash   │ │ (Cloudflare R2│
             │   or RDS)    │ │  or Fly    │ │  or AWS S3)   │
             └──────────────┘ └────────────┘ └───────────────┘
                                    │
                                    ▼
                           ┌────────────────┐
                           │  Celery Worker │
                           │  (same cloud,  │
                           │  separate proc)│
                           └────────────────┘
```

### MVP Cloud Options (cost-optimised)

| Service        | Option A (cheapest)         | Option B (more control)   |
| -------------- | --------------------------- | ------------------------- |
| Frontend       | Vercel (free tier)          | Self-hosted on Fly.io     |
| API            | Railway                     | Fly.io                    |
| Workers        | Railway (same app)          | Fly.io (separate machine) |
| PostgreSQL     | Supabase (free tier)        | Neon or Railway Postgres  |
| Redis          | Upstash (free tier)         | Fly.io Redis              |
| Object Storage | Cloudflare R2 (free egress) | AWS S3                    |

---

## CI/CD Pipeline

`.github/workflows/ci.yml`:

```yaml
name: CI

on:
  pull_request:
    branches: [main]
  push:
    branches: [main]

jobs:
  backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install -e ".[dev]"
        working-directory: apps/api
      - run: ruff check .
        working-directory: apps/api
      - run: mypy app/
        working-directory: apps/api
      - run: pytest tests/unit/ -q
        working-directory: apps/api

  frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: pnpm/action-setup@v3
      - uses: actions/setup-node@v4
        with: { node-version: "20" }
      - run: pnpm install --frozen-lockfile
        working-directory: apps/web
      - run: pnpm lint
        working-directory: apps/web
      - run: pnpm type-check
        working-directory: apps/web
      - run: pnpm build
        working-directory: apps/web

  deploy:
    needs: [backend, frontend]
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Deploy API
        run: # deploy command for chosen cloud provider
      - name: Run migrations
        run: alembic upgrade head
```

---

## Secrets Management

| Environment | Method                                                                          |
| ----------- | ------------------------------------------------------------------------------- |
| Local       | `.env` file (gitignored)                                                        |
| CI/CD       | GitHub Actions Secrets                                                          |
| Production  | Cloud provider secrets (Fly.io secrets, Railway variables, AWS Secrets Manager) |

No secrets ever in code, committed files, or container images.

---

## Monitoring Stack (Production)

| Tool                                             | Purpose                                          |
| ------------------------------------------------ | ------------------------------------------------ |
| Sentry                                           | Error tracking and alerting (backend + frontend) |
| Structured logs → log aggregation                | Application log search and retention             |
| Uptime monitoring (UptimeRobot or Better Uptime) | HTTP health check alerts                         |
| `pg_stat_statements`                             | Slow query detection                             |

Post-MVP additions: OpenTelemetry + Grafana for full metrics and tracing.

---

## Related Documents

- [`system-architecture.md`](./system-architecture.md) — overall system diagram
- [`backend-architecture.md`](./backend-architecture.md) — Celery worker and API config
- [`../08-development/deployment-plan.md`](../08-development/deployment-plan.md) — step-by-step deployment procedures
