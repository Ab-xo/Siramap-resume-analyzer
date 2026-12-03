# Data Model

## Overview

This document describes the entity relationships, table structures, and key design decisions for SiraMap's primary data store (PostgreSQL).

The model is designed to support:

- Multiple resume versions per user
- Multiple job analyses per resume version
- Version comparison (v1 vs v2 delta)
- Full data deletion per user or per entity
- Future extension to a persistent candidate profile beyond individual resumes

---

## Entity Relationship Diagram

```
┌──────────┐       ┌───────────────┐       ┌──────────────────┐
│  User    │──────<│    Resume     │──────<│  ResumeVersion   │
└──────────┘  1:N  └───────────────┘  1:N  └────────┬─────────┘
                                                     │
                                         ┌───────────┴──────────┐
                                         │                      │
                                ┌────────▼──────┐    ┌──────────▼────────┐
                                │CandidateProfile│    │    Embedding      │
                                └───────────────┘    └───────────────────┘
                                         │
                                ┌────────▼──────────┐
                                │     Analysis      │──────< Recommendation
                                └────────┬──────────┘
                                         │
                          ┌──────────────┼──────────────┐
                          │              │              │
                 ┌────────▼──────┐ ┌─────▼──────┐ ┌────▼──────────┐
                 │ SkillMatch    │ │  GapResult  │ │  JobProfile   │
                 └───────────────┘ └────────────┘ └───────────────┘
```

---

## Core Tables

### `users`

```sql
CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email           VARCHAR(255) UNIQUE NOT NULL,
    password_hash   VARCHAR(255) NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at      TIMESTAMPTZ,             -- soft delete
    is_active       BOOLEAN NOT NULL DEFAULT TRUE
);
```

Notes:

- Email is stored but never logged
- `deleted_at` enables soft-delete with scheduled hard-delete

---

### `resumes`

```sql
CREATE TABLE resumes (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    display_name    VARCHAR(255),            -- user-assigned label (optional)
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at      TIMESTAMPTZ
);
```

Notes:

- A "resume" is a logical container. Individual uploads are `resume_versions`.

---

### `resume_versions`

```sql
CREATE TABLE resume_versions (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    resume_id       UUID NOT NULL REFERENCES resumes(id) ON DELETE CASCADE,
    version_number  INTEGER NOT NULL,
    file_key        VARCHAR(500),            -- object storage key (nullable for text paste)
    file_type       VARCHAR(10),             -- pdf | docx | txt
    file_size_bytes INTEGER,
    raw_text        TEXT,                    -- extracted text (or pasted text)
    parse_status    VARCHAR(20) NOT NULL DEFAULT 'pending',
                                             -- pending | processing | complete | failed | partial
    parse_error     TEXT,
    uploaded_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at      TIMESTAMPTZ,
    UNIQUE(resume_id, version_number)
);
```

---

### `candidate_profiles`

```sql
CREATE TABLE candidate_profiles (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    resume_version_id   UUID NOT NULL UNIQUE REFERENCES resume_versions(id) ON DELETE CASCADE,
    profile_json        JSONB NOT NULL,      -- full structured profile
    career_level        VARCHAR(20),         -- entry | junior | mid | senior | staff | principal
    total_years_exp     DECIMAL(4,1),
    primary_domain      VARCHAR(100),
    skill_count         INTEGER,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

---

### `job_profiles`

```sql
CREATE TABLE job_profiles (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    raw_text            TEXT NOT NULL,
    profile_json        JSONB NOT NULL,      -- structured requirement profile
    role_title          VARCHAR(255),
    seniority           VARCHAR(50),
    parse_status        VARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at          TIMESTAMPTZ
);
```

---

### `analyses`

```sql
CREATE TABLE analyses (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    resume_version_id   UUID NOT NULL REFERENCES resume_versions(id),
    job_profile_id      UUID NOT NULL REFERENCES job_profiles(id),
    status              VARCHAR(20) NOT NULL DEFAULT 'pending',
                                             -- pending | processing | complete | failed
    alignment_summary   JSONB,               -- per-category scores
    overall_score       DECIMAL(4,3),        -- 0.000–1.000
    error_message       TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at        TIMESTAMPTZ,
    deleted_at          TIMESTAMPTZ
);
```

---

### `skill_matches`

```sql
CREATE TABLE skill_matches (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_id         UUID NOT NULL REFERENCES analyses(id) ON DELETE CASCADE,
    canonical_name      VARCHAR(255) NOT NULL,
    importance          VARCHAR(20) NOT NULL,    -- required | preferred
    alignment           VARCHAR(20) NOT NULL,    -- strong | moderate | partial | missing
    alignment_score     DECIMAL(4,3),
    evidence_source     JSONB,                   -- {section, excerpt}
    signals             JSONB,                   -- {direct, graph, semantic, lexical}
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

---

### `gap_results`

```sql
CREATE TABLE gap_results (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_id         UUID NOT NULL REFERENCES analyses(id) ON DELETE CASCADE,
    skill_match_id      UUID REFERENCES skill_matches(id),
    canonical_name      VARCHAR(255) NOT NULL,
    severity            VARCHAR(20) NOT NULL,    -- critical | significant | moderate | minor
    gap_type            VARCHAR(30) NOT NULL,    -- absent | under_represented | implicit_only | experience_gap
    priority            VARCHAR(10) NOT NULL,    -- HIGH | MEDIUM | LOW
    priority_score      DECIMAL(4,3),
    explanation         TEXT,
    job_context         TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

---

### `recommendations`

```sql
CREATE TABLE recommendations (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_id         UUID NOT NULL REFERENCES analyses(id) ON DELETE CASCADE,
    gap_result_id       UUID REFERENCES gap_results(id),
    canonical_name      VARCHAR(255) NOT NULL,
    priority            VARCHAR(10) NOT NULL,    -- HIGH | MEDIUM | LOW
    priority_score      DECIMAL(4,3),
    rec_type            VARCHAR(30) NOT NULL,    -- genuine_gap | improve_representation | explicit_naming | experience_depth
    title               VARCHAR(500),
    body                TEXT,
    honesty_note        TEXT,
    action_suggestion   TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

---

### `embeddings`

```sql
CREATE TABLE embeddings (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    resume_version_id   UUID NOT NULL REFERENCES resume_versions(id) ON DELETE CASCADE,
    content_type        VARCHAR(50) NOT NULL,    -- skill | experience_bullet | project_description
    content_text        TEXT NOT NULL,
    embedding           VECTOR(1536),            -- pgvector; dimension matches model output
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX ON embeddings USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);
```

---

## Key Design Decisions

### JSONB for Structured Outputs

`profile_json`, `alignment_summary`, `signals`, and `evidence_source` are stored as JSONB. Rationale:

- Schema evolves as the AI pipeline improves
- JSONB is queryable (GIN index) without migrating columns
- Avoids premature normalisation of deeply nested AI output

When a field becomes stable and frequently queried, it is promoted to a dedicated column (e.g. `career_level`, `overall_score`).

---

### Soft Delete Pattern

All user-owned entities use `deleted_at` timestamptz. Rationale:

- Grace period for accidental deletion
- Cascade hard delete via scheduled job (runs nightly)
- Audit trail for support requests

---

### Cascade Deletes

`ON DELETE CASCADE` is applied at the foreign key level for child entities. This ensures that deleting a user cascades through resumes → resume_versions → candidate_profiles → analyses → skill_matches → gap_results → recommendations → embeddings without requiring application-level orchestration.

---

### pgvector for Embeddings

Using `pgvector` extension on PostgreSQL avoids introducing a separate vector database at MVP. The `ivfflat` index supports approximate nearest-neighbour search at acceptable latency for the expected data volume.

If embedding volume scales beyond pgvector's performance envelope, migration to Qdrant or Pinecone can be done without changing the embedding generation pipeline — only the storage layer changes.

---

## Indexes

```sql
-- Auth
CREATE INDEX idx_users_email ON users(email);

-- Resume lookups
CREATE INDEX idx_resumes_user_id ON resumes(user_id);
CREATE INDEX idx_resume_versions_resume_id ON resume_versions(resume_id);

-- Analysis lookups
CREATE INDEX idx_analyses_user_id ON analyses(user_id);
CREATE INDEX idx_analyses_resume_version_id ON analyses(resume_version_id);
CREATE INDEX idx_analyses_status ON analyses(status);

-- Matching
CREATE INDEX idx_skill_matches_analysis_id ON skill_matches(analysis_id);
CREATE INDEX idx_gap_results_analysis_id ON gap_results(analysis_id);
CREATE INDEX idx_recommendations_analysis_id ON recommendations(analysis_id);

-- Embeddings
CREATE INDEX ON embeddings USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);
```

---

## Related Documents

- [`resume-schema.md`](./resume-schema.md) — full JSON schema for `profile_json`
- [`job-schema.md`](./job-schema.md) — full JSON schema for job requirement profiles
- [`../05-architecture/database-design.md`](../05-architecture/database-design.md) — migrations, connection pooling, backup strategy
