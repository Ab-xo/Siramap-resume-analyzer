# Data Strategy

## Overview

Data is the foundation of SiraMap's intelligence. This document defines how data is collected, stored, processed, protected, and evolved over the life of the platform. Every architectural decision about data must trace back to one of three principles:

1. **Minimise what you hold** — only store what is necessary for the system to function
2. **Trust nothing that comes in** — all user-supplied data is untrusted until validated and structured
3. **Make data replaceable** — design so that raw inputs can be reprocessed if the extraction pipeline improves

---

## Data Categories

### Category 1 — Identity & Auth Data

What it is: user accounts, credentials, session tokens

| Field          | Storage                | Retention              |
| -------------- | ---------------------- | ---------------------- |
| Email address  | PostgreSQL (encrypted) | Until account deletion |
| Password hash  | PostgreSQL             | Until account deletion |
| Session tokens | Redis (TTL-bound)      | Until expiry           |

Risk level: **HIGH** — PII. Must be encrypted at rest and never logged.

---

### Category 2 — Raw Resume Files

What it is: uploaded PDF, DOCX, or TXT files as submitted by the user

| Field                                             | Storage                   | Retention                                |
| ------------------------------------------------- | ------------------------- | ---------------------------------------- |
| Resume file                                       | Object storage (S3/MinIO) | Until user deletes or account is deleted |
| File reference (path/key)                         | PostgreSQL                | Until resume record deleted              |
| Upload metadata (filename, size, type, timestamp) | PostgreSQL                | Until resume record deleted              |

Risk level: **HIGH** — files may contain full PII (name, address, phone, DOB). Files are never read by anything other than the parsing pipeline.

---

### Category 3 — Structured Candidate Profiles

What it is: the normalised JSON output of the resume parsing pipeline

| Field                  | Storage                   | Retention                    |
| ---------------------- | ------------------------- | ---------------------------- |
| Extracted profile JSON | PostgreSQL (JSONB column) | Until resume version deleted |
| Embeddings             | PostgreSQL via pgvector   | Until resume version deleted |
| Skill list (canonical) | PostgreSQL                | Until resume version deleted |

Risk level: **MEDIUM** — still contains PII (name, contact) but in structured form. Deleteable on request.

---

### Category 4 — Job Descriptions & Requirement Profiles

What it is: job description text submitted by users, and the structured extraction output

| Field                    | Storage            | Retention              |
| ------------------------ | ------------------ | ---------------------- |
| Raw JD text              | PostgreSQL         | Until analysis deleted |
| Requirement profile JSON | PostgreSQL (JSONB) | Until analysis deleted |

Risk level: **LOW** — no PII; public job description data. However, user's analysis context is private.

---

### Category 5 — Analysis Results

What it is: alignment maps, gap analyses, recommendation lists

| Field                                         | Storage            | Retention              |
| --------------------------------------------- | ------------------ | ---------------------- |
| Alignment map (per-requirement match results) | PostgreSQL (JSONB) | Until analysis deleted |
| Gap analysis output                           | PostgreSQL (JSONB) | Until analysis deleted |
| Recommendations                               | PostgreSQL         | Until analysis deleted |

Risk level: **MEDIUM** — reveals candidate's skill profile indirectly. Deleteable on request.

---

### Category 6 — Operational & Observability Data

What it is: logs, metrics, error reports, LLM usage

| Field                                        | Storage                 | Retention       |
| -------------------------------------------- | ----------------------- | --------------- |
| Application logs                             | Log aggregation service | 30 days rolling |
| LLM call logs (model, tokens, latency, cost) | Internal log store      | 90 days         |
| Error reports (Sentry)                       | Sentry                  | 90 days         |
| Job queue events                             | Redis (transient)       | Until processed |

Risk level: **LOW** — logs must never contain PII or resume content. Structured logging with explicit PII exclusion rules required.

---

## Data Flow Summary

```
User uploads resume
        ↓
Raw file → Object Storage (encrypted)
File reference → PostgreSQL
        ↓
Parsing pipeline reads file (worker)
        ↓
Extracted text → LLM (external API call — see privacy note below)
        ↓
Structured profile JSON → PostgreSQL
Embeddings → PostgreSQL (pgvector)
        ↓
User submits job description
        ↓
JD text → LLM extraction
Requirement profile → PostgreSQL
        ↓
Matching engine reads both profiles from PostgreSQL
        ↓
Analysis results → PostgreSQL
        ↓
User reads analysis from PostgreSQL via API
```

---

## External AI Provider Data Policy

Resume text is sent to an external LLM provider (e.g. OpenAI) during the extraction phase. This has privacy implications.

Requirements before any external AI provider is used:

- Provider's data retention policy must be reviewed and documented
- Provider must support opting out of training data usage (e.g. OpenAI API does not use API data for training by default)
- This policy must be disclosed in the user-facing privacy policy

For MVP: OpenAI API with training data opt-out confirmed.
Post-MVP: evaluate self-hosted or privacy-first alternatives (e.g. Anthropic, Azure OpenAI with data residency controls).

---

## Data Reprocessability Principle

Raw resume files are stored separately from structured profiles. This is intentional.

If the parsing pipeline improves (better extraction, improved normalisation, new schema fields), the raw file can be reprocessed at any time to produce an updated candidate profile — without requiring the user to re-upload.

This decoupling is essential for iterating on AI quality over time.

---

## Data Deletion Requirements

| User Action            | What Is Deleted                                                      | Timeframe                   |
| ---------------------- | -------------------------------------------------------------------- | --------------------------- |
| Delete single resume   | File from object storage + resume record + profile JSON + embeddings | Hard delete within 24 hours |
| Delete single analysis | Alignment map + gap analysis + recommendations + JD record           | Hard delete within 24 hours |
| Delete account         | All of the above + user record + session data                        | Hard delete within 24 hours |

Soft-delete pattern is used internally (deleted_at timestamp) to allow grace period, then a scheduled cleanup job performs hard deletion.

---

## Data Validation Principles

All data entering the system passes through validation layers:

| Entry Point        | Validation                                                      |
| ------------------ | --------------------------------------------------------------- |
| File upload        | File type (magic bytes), file size, basic content check         |
| JD text input      | Minimum length, character encoding, HTML/injection sanitisation |
| LLM output         | Schema validation via Pydantic — rejected if invalid            |
| API request bodies | Pydantic schema validation on every endpoint                    |
| Database writes    | ORM-level constraints + database-level constraints              |

---

## Related Documents

- [`data-model.md`](./data-model.md) — entity relationships and database structure
- [`resume-schema.md`](./resume-schema.md) — full candidate profile JSON schema
- [`job-schema.md`](./job-schema.md) — full job requirement profile JSON schema
- [`taxonomy.md`](./taxonomy.md) — canonical skill taxonomy and relationship data
- [`../06-security/pii-handling.md`](../06-security/pii-handling.md) — PII handling in detail
- [`../06-security/privacy.md`](../06-security/privacy.md) — user-facing privacy policy framework
