# Database Design

## Overview

SiraMap uses PostgreSQL as its primary data store. This document covers the operational design: connection management, migrations, query patterns, backup strategy, and performance considerations.

For the schema definition (tables, columns, relationships), see [`../04-data/data-model.md`](../04-data/data-model.md).

---

## PostgreSQL Version and Extensions

| Component          | Version / Setting                      |
| ------------------ | -------------------------------------- |
| PostgreSQL         | 15+                                    |
| pgvector           | 0.5.0+                                 |
| pg_stat_statements | Enabled (query performance monitoring) |
| Encoding           | UTF-8                                  |
| Timezone           | UTC (all timestamps stored in UTC)     |

Extensions enabled:

```sql
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgvector";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";
```

---

## Connection Pooling

Raw database connections are expensive. The application uses a connection pool to manage them.

### Development (Docker Compose)

SQLAlchemy async connection pool:

```python
engine = create_async_engine(
    settings.database_url,
    pool_size=5,
    max_overflow=10,
    pool_timeout=30,
    pool_recycle=3600,
    echo=False  # set True only in debug mode
)
```

### Production

PgBouncer in transaction pooling mode sits between the application and PostgreSQL:

```
FastAPI instances (N)
      ↓
PgBouncer (transaction pooling, pool_size=20)
      ↓
PostgreSQL (max_connections=100)
```

This allows many application instances to share a small number of actual database connections efficiently.

---

## Migration Management

Database schema changes are managed exclusively through Alembic. No manual schema changes are ever applied to production.

### Migration Workflow

```bash
# Generate a new migration from model changes
alembic revision --autogenerate -m "add_job_profiles_table"

# Review the generated file before applying
# migrations/versions/<timestamp>_add_job_profiles_table.py

# Apply to local
alembic upgrade head

# Apply to production (in CI/CD pipeline, pre-deploy step)
alembic upgrade head
```

### Migration Rules

- Every migration must be reversible: `upgrade()` and `downgrade()` both implemented
- Never delete columns in a single migration — deprecate first (rename with `_deprecated`), remove in a later release
- JSONB column structure changes do not require migrations — but schema version field in the JSON must be incremented
- All migrations run in a transaction — failed migrations roll back automatically

---

## Query Patterns

### Pattern 1 — User's Analysis List

```sql
SELECT
    a.id,
    a.status,
    a.overall_score,
    a.created_at,
    rv.version_number,
    jp.role_title
FROM analyses a
JOIN resume_versions rv ON rv.id = a.resume_version_id
JOIN job_profiles jp ON jp.id = a.job_profile_id
WHERE a.user_id = $1
  AND a.deleted_at IS NULL
ORDER BY a.created_at DESC
LIMIT 20;
```

Indexes used: `idx_analyses_user_id`, `idx_analyses_status`

---

### Pattern 2 — Full Analysis Result

```sql
-- Single query loads the analysis + gaps + recommendations
SELECT
    a.*,
    json_agg(gr.*) AS gaps,
    json_agg(r.*) AS recommendations
FROM analyses a
LEFT JOIN gap_results gr ON gr.analysis_id = a.id
LEFT JOIN recommendations r ON r.analysis_id = a.id
WHERE a.id = $1
  AND a.user_id = $2
GROUP BY a.id;
```

---

### Pattern 3 — Semantic Search (pgvector)

```sql
SELECT
    e.content_type,
    e.content_text,
    e.entity,
    1 - (e.embedding <=> $1::vector) AS similarity
FROM embeddings e
WHERE e.resume_version_id = $2
ORDER BY e.embedding <=> $1::vector
LIMIT 5;
```

`$1` is the embedding of the job requirement. `<=>` is the cosine distance operator from pgvector.

The `ivfflat` index makes this query efficient:

```sql
CREATE INDEX ON embeddings USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);
```

---

## Soft Delete and Cleanup

All user-owned entities use `deleted_at TIMESTAMPTZ`. The application filters on `WHERE deleted_at IS NULL` for all normal reads.

A scheduled cleanup job runs nightly:

```python
# workers/cleanup_tasks.py
@celery_app.task
def hard_delete_expired_records():
    cutoff = datetime.utcnow() - timedelta(hours=24)

    # Hard delete in order (children before parents)
    db.execute("DELETE FROM recommendations WHERE analysis_id IN (...)")
    db.execute("DELETE FROM gap_results WHERE ...")
    db.execute("DELETE FROM skill_matches WHERE ...")
    db.execute("DELETE FROM analyses WHERE deleted_at < :cutoff", {"cutoff": cutoff})
    db.execute("DELETE FROM embeddings WHERE ...")
    db.execute("DELETE FROM candidate_profiles WHERE ...")
    db.execute("DELETE FROM resume_versions WHERE deleted_at < :cutoff", ...)
    db.execute("DELETE FROM resumes WHERE ...")
    db.execute("DELETE FROM job_profiles WHERE ...")
    db.execute("DELETE FROM users WHERE deleted_at < :cutoff", ...)
```

Object storage cleanup runs in the same job via the storage SDK.

---

## Backup Strategy

| Type                       | Frequency  | Retention         | Method                       |
| -------------------------- | ---------- | ----------------- | ---------------------------- |
| Full database dump         | Daily      | 30 days           | `pg_dump` → object storage   |
| WAL archiving (continuous) | Continuous | 7 days            | PostgreSQL WAL-G or pgBarman |
| Point-in-time recovery     | Available  | Up to 7 days back | WAL + base backup            |

Backup files are encrypted at rest and stored in a separate object storage bucket from resume files.

Restore procedure is documented and tested quarterly.

---

## Performance Monitoring

`pg_stat_statements` exposes query performance:

```sql
SELECT
    query,
    calls,
    total_exec_time / calls AS avg_ms,
    rows / calls AS avg_rows
FROM pg_stat_statements
ORDER BY total_exec_time DESC
LIMIT 20;
```

Slow queries (> 100ms average) are flagged in the observability dashboard.

---

## JSONB Indexing

JSONB columns (`profile_json`, `signals`, `alignment_summary`) support GIN indexes for querying nested fields when needed:

```sql
-- Example: index on skill canonical names inside profile_json
CREATE INDEX idx_profile_skills ON candidate_profiles
USING gin ((profile_json -> 'skills'));
```

GIN indexes are only added when a specific query pattern is confirmed — not speculatively.

---

## Related Documents

- [`../04-data/data-model.md`](../04-data/data-model.md) — full schema (tables, columns, relationships)
- [`infrastructure.md`](./infrastructure.md) — PostgreSQL container config, environment variables
- [`../06-security/security.md`](../06-security/security.md) — encryption at rest, access controls
