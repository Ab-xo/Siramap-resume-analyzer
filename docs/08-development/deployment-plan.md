# Deployment Plan

## Overview

This document covers the step-by-step procedures for deploying SiraMap to production, managing ongoing releases, and handling rollbacks. It is the operational reference for Phase 8 and beyond.

---

## Deployment Environments

| Environment | Purpose                                     | Trigger                                     |
| ----------- | ------------------------------------------- | ------------------------------------------- |
| Local       | Development and testing                     | Manual: `docker-compose up`                 |
| Staging     | Integration testing, pre-release validation | PR merge to `staging` branch                |
| Production  | Live user traffic                           | PR merge to `main` after staging validation |

Staging is a mirror of production with isolated data. No production data is ever used in staging.

---

## Pre-Deployment Checklist (First Production Deploy)

Complete all items before the first production deployment. This is a one-time setup:

### Infrastructure

- [ ] Domain name registered and DNS configured in Cloudflare
- [ ] TLS certificate provisioned (Cloudflare handles this automatically)
- [ ] Cloud provider account set up with appropriate IAM roles
- [ ] PostgreSQL database provisioned (Supabase / Neon / RDS)
- [ ] Redis provisioned (Upstash / Fly.io)
- [ ] Object storage bucket created with private ACL + SSE enabled
- [ ] Compute environment provisioned (Fly.io / Railway / EC2)
- [ ] Secrets added to cloud provider secrets manager

### Application

- [ ] All environment variables configured in production environment
- [ ] `ENVIRONMENT=production` set
- [ ] `LOG_LEVEL=info` set
- [ ] `DEBUG=false` (no Swagger UI in production)
- [ ] Sentry DSN configured and error tracking confirmed
- [ ] Health check endpoints verified: `GET /health` on API returns `{"status":"ok"}`

### Security

- [ ] All items in `security.md` pre-launch checklist verified
- [ ] All items in `ai-safety.md` pre-launch checklist verified
- [ ] Rate limiting tested: 6th request/min to `/auth/login` returns 429
- [ ] CORS tested: request from non-allowlisted origin is rejected
- [ ] File upload tested with disallowed file type → rejected
- [ ] Auth tested: protected endpoint without token returns 401

### Data

- [ ] Database migrations run cleanly on production database: `alembic upgrade head`
- [ ] pgvector extension enabled on production PostgreSQL
- [ ] Object storage bucket accessible from API worker

### CI/CD

- [ ] GitHub Actions secrets set (all secrets from `.env.example`)
- [ ] Deploy workflow tested on a staging push
- [ ] Rollback procedure tested

---

## Initial Production Deployment Procedure

### Step 1 — Deploy Database

```bash
# From local with production DATABASE_URL set
alembic upgrade head

# Verify
psql $DATABASE_URL -c "\dt"
# Should show all tables from data-model.md
```

### Step 2 — Deploy API

```bash
# Via CI/CD (recommended)
git checkout main
git push origin main
# CI/CD pipeline builds image → runs migrations → deploys

# Manual fallback (Fly.io example)
fly deploy --app siramap-api --config fly.api.toml
```

### Step 3 — Deploy Worker

```bash
# Worker is a separate process running the same image with different CMD
fly deploy --app siramap-worker --config fly.worker.toml
# CMD: celery -A app.workers.celery_app worker --loglevel=info
```

### Step 4 — Deploy Frontend

```bash
# Vercel (recommended for Next.js)
vercel --prod

# Or self-hosted
fly deploy --app siramap-web --config fly.web.toml
```

### Step 5 — Smoke Test Production

```bash
# Run the smoke test script
python scripts/smoke_test.py --env production

# Manual steps:
# 1. Register a test account
# 2. Upload a sample PDF resume
# 3. Verify parsing completes within 30 seconds
# 4. Paste a sample job description
# 5. Run analysis
# 6. Verify full analysis dashboard renders
# 7. Verify recommendations are present
# 8. Delete the test account and verify data is removed
```

---

## Ongoing Release Process

Every code change follows this flow:

```
Local development
       ↓
Feature branch PR
  → CI: lint + type check + unit tests + eval check
  → Code review
  → Merge to main
       ↓
Staging auto-deploy
  → Smoke tests run automatically
  → Integration tests run
       ↓
Manual staging validation (for significant changes)
  → QA sign-off
       ↓
Production deploy
  → Triggered automatically on staging pass
  → Or manually promoted: `fly deploy --app siramap-api`
       ↓
Post-deploy verification
  → Health checks green
  → Error rate normal in Sentry
  → No latency spikes
```

---

## Database Migration Procedure

Migrations run automatically as part of the deployment (before the new API image starts serving traffic):

```dockerfile
# In API Dockerfile CMD:
CMD alembic upgrade head && uvicorn app.main:app ...
```

### Zero-Downtime Migration Rules

To maintain zero downtime during schema changes:

1. **Additive changes** (new columns, new tables): safe to deploy with no downtime
2. **Removing columns**: use a two-step process:
   - Deploy 1: stop reading the column (app code no longer uses it)
   - Deploy 2: drop the column from the schema
3. **Renaming columns**: three-step process:
   - Deploy 1: add new column, write to both old and new
   - Deploy 2: migrate reads to new column
   - Deploy 3: drop old column
4. **Never** rename or drop a column in a single deploy

---

## Rollback Procedure

### Application Rollback (within 30 minutes of deploy)

```bash
# Fly.io: roll back to previous release
fly releases list --app siramap-api
fly deploy --image <previous-image-tag> --app siramap-api
```

### Database Rollback

If a migration must be reverted:

```bash
# Roll back one migration
alembic downgrade -1

# Roll back to a specific revision
alembic downgrade <revision_id>
```

**Important:** Every migration must have a working `downgrade()` function. This is enforced in code review.

### Data Recovery

If data corruption occurs:

```bash
# Restore from latest backup (pg_dump)
pg_restore --clean --no-acl --no-owner \
  -h $DB_HOST -U $DB_USER -d $DB_NAME \
  backup_latest.dump

# Point-in-time recovery (if WAL archiving enabled)
# Follow cloud provider's PITR procedure
```

---

## Scaling Procedures

### Scale API Horizontally

```bash
# Fly.io: increase machine count
fly scale count 3 --app siramap-api
```

### Scale Workers

```bash
# Increase worker instances
fly scale count 2 --app siramap-worker

# Or increase concurrency per worker (Celery config)
# CELERY_WORKER_CONCURRENCY=8
```

### Scale Database

- Upgrade PostgreSQL instance tier via cloud provider console
- Enable read replicas for read-heavy query patterns (post-MVP)
- PgBouncer connection pooling already configured

---

## Monitoring Runbook

### Daily Checks

```
□ Sentry: no new HIGH severity errors
□ Health endpoints: all green
□ Analysis success rate: ≥ 99%
□ P90 latency: < 60 seconds
```

### Weekly Checks

```
□ LLM cost: within expected budget
□ Failed job count in dead-letter queue: addressed
□ Database backup: last backup confirmed successful
□ Dependency audit: pip-audit and pnpm audit clean
```

### Alert Responses

| Alert                                 | Likely Cause                              | First Response                            |
| ------------------------------------- | ----------------------------------------- | ----------------------------------------- |
| API health check failing              | Deploy failure or OOM                     | Check deploy logs; restart if needed      |
| Analysis failure rate > 5%            | LLM API issue or schema change            | Check AI worker logs; check OpenAI status |
| P90 latency > 120s                    | Worker queue backlog or LLM latency spike | Scale workers; check Redis queue depth    |
| Error rate spike in Sentry            | New bug introduced                        | Roll back if > 1% error rate; investigate |
| PostgreSQL connection pool exhaustion | Traffic spike or connection leak          | Scale PgBouncer pool size; restart API    |

---

## Environment Configuration Reference (Production)

```bash
# Database
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/siramap

# Redis
REDIS_URL=redis://...

# Object Storage (Cloudflare R2 example)
OBJECT_STORAGE_ENDPOINT=https://<account_id>.r2.cloudflarestorage.com
OBJECT_STORAGE_BUCKET=siramap-resumes
OBJECT_STORAGE_ACCESS_KEY=<r2_access_key>
OBJECT_STORAGE_SECRET_KEY=<r2_secret_key>

# AI
OPENAI_API_KEY=sk-...

# Auth
JWT_SECRET=<64+ random characters>
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=15
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

# App
ENVIRONMENT=production
LOG_LEVEL=info
DEBUG=false
MAX_UPLOAD_SIZE_MB=10
CELERY_WORKER_CONCURRENCY=4
FRONTEND_URL=https://siramap.com

# Observability
SENTRY_DSN=https://...@sentry.io/...
```

---

## Related Documents

- [`roadmap.md`](./roadmap.md) — Phase 8 objectives
- [`milestones.md`](./milestones.md) — Phase 8 milestone checklist
- [`../05-architecture/infrastructure.md`](../05-architecture/infrastructure.md) — Docker, Compose, CI/CD config
- [`../06-security/security.md`](../06-security/security.md) — Pre-launch security checklist
- [`../06-security/ai-safety.md`](../06-security/ai-safety.md) — Pre-launch AI safety checklist
