# Non-Functional Requirements

## Overview

Non-functional requirements define how the system behaves — quality attributes that cut across features. These are binding constraints, not optional goals.

---

## Performance

| ID      | Requirement                                      | Target             |
| ------- | ------------------------------------------------ | ------------------ |
| PERF-01 | API response time for synchronous endpoints      | < 300 ms (p95)     |
| PERF-02 | Resume upload acknowledgement (async job queued) | < 2 seconds        |
| PERF-03 | Full analysis pipeline completion time           | < 60 seconds (p90) |
| PERF-04 | Dashboard load time (cached analysis)            | < 500 ms           |
| PERF-05 | Database query response for indexed lookups      | < 50 ms (p95)      |
| PERF-06 | LLM call timeout (per individual call)           | 30 seconds max     |
| PERF-07 | Background job queue depth at steady state       | < 100 pending jobs |

---

## Scalability

| ID       | Requirement                                                                                  |
| -------- | -------------------------------------------------------------------------------------------- |
| SCALE-01 | The backend must be horizontally scalable — stateless API instances behind a load balancer   |
| SCALE-02 | Background workers must be independently scalable from the API                               |
| SCALE-03 | Database connections must use a connection pool (e.g. PgBouncer or SQLAlchemy pool)          |
| SCALE-04 | Object storage must support unlimited file volume without code changes                       |
| SCALE-05 | The system must handle at least 100 concurrent analysis requests in production configuration |

---

## Reliability

| ID     | Requirement                                                                 | Target                 |
| ------ | --------------------------------------------------------------------------- | ---------------------- |
| REL-01 | System uptime                                                               | ≥ 99.5% monthly        |
| REL-02 | Background job failure rate                                                 | < 1% of submitted jobs |
| REL-03 | Failed jobs must be retried automatically                                   | Up to 3 attempts       |
| REL-04 | Failed jobs beyond retries must be moved to a dead-letter queue and alerted | Required               |
| REL-05 | Database must have automated daily backups                                  | Required               |
| REL-06 | Object storage files must have versioning enabled                           | Required               |
| REL-07 | No single point of failure in the production deployment                     | Required               |

---

## Security

| ID     | Requirement                                                                                                                 |
| ------ | --------------------------------------------------------------------------------------------------------------------------- |
| SEC-01 | All data in transit must use TLS 1.2 or higher                                                                              |
| SEC-02 | All data at rest must be encrypted (database and object storage)                                                            |
| SEC-03 | Passwords must be hashed using bcrypt or Argon2 — never stored plaintext                                                    |
| SEC-04 | API endpoints must require authentication (JWT or session token)                                                            |
| SEC-05 | Users must only be able to access their own resumes, analyses, and profiles                                                 |
| SEC-06 | File uploads must be validated for type, size, and content before processing                                                |
| SEC-07 | Uploaded documents must be treated as untrusted input; never executed or trusted                                            |
| SEC-08 | The system must implement rate limiting on all public API endpoints                                                         |
| SEC-09 | Secrets (API keys, DB credentials) must never be hardcoded; must be injected via environment variables or a secrets manager |
| SEC-10 | The system must defend against prompt injection via uploaded documents                                                      |

> Full security requirements: [`../06-security/security.md`](../06-security/security.md)

---

## Privacy

| ID      | Requirement                                                                               |
| ------- | ----------------------------------------------------------------------------------------- |
| PRIV-01 | Users must be able to delete all their data (resume files, analyses, profile) at any time |
| PRIV-02 | Resume content must not be used for AI model training without explicit consent            |
| PRIV-03 | PII must not appear in application logs                                                   |
| PRIV-04 | Third-party AI providers must be evaluated for data retention policies before use         |
| PRIV-05 | Data retention policy must be documented and accessible to users                          |

> Full privacy requirements: [`../06-security/privacy.md`](../06-security/privacy.md)

---

## Maintainability

| ID       | Requirement                                                                          |
| -------- | ------------------------------------------------------------------------------------ |
| MAINT-01 | All services must be containerised with Docker                                       |
| MAINT-02 | Local development environment must be reproducible with a single `docker-compose up` |
| MAINT-03 | Database schema changes must be managed with migration files (Alembic)               |
| MAINT-04 | All environment-specific configuration must use environment variables                |
| MAINT-05 | CI pipeline must run on every pull request (lint, type check, tests)                 |
| MAINT-06 | Codebase must pass a linter (Ruff for Python, ESLint for TypeScript) without errors  |

---

## Observability

| ID     | Requirement                                                                    |
| ------ | ------------------------------------------------------------------------------ |
| OBS-01 | All API requests must be logged with: method, path, status code, latency       |
| OBS-02 | All background jobs must log: start, completion, failure, duration             |
| OBS-03 | All LLM calls must log: model, token usage, latency, cost estimate             |
| OBS-04 | Application errors must be reported to an error tracking service (e.g. Sentry) |
| OBS-05 | Structured JSON logging must be used (not ad-hoc print statements)             |
| OBS-06 | Health check endpoints must exist for all services (`GET /health`)             |

---

## AI-Specific Quality Requirements

| ID    | Requirement                                                                                                                     |
| ----- | ------------------------------------------------------------------------------------------------------------------------------- |
| AI-01 | Skill extraction precision must meet minimum threshold (see [`../07-evaluation/ai-metrics.md`](../07-evaluation/ai-metrics.md)) |
| AI-02 | AI outputs must not be surfaced to the user without validation against the structured extraction                                |
| AI-03 | The system must detect and reject malformed LLM outputs rather than passing them through                                        |
| AI-04 | Hallucinated evidence (skills claimed not present in resume) must be blocked                                                    |
| AI-05 | All LLM-generated recommendations must trace to a specific gap in structured data                                               |

---

## Usability

| ID     | Requirement                                                                                                      |
| ------ | ---------------------------------------------------------------------------------------------------------------- |
| USE-01 | The application must be fully usable on desktop browsers (Chrome, Firefox, Safari, Edge)                         |
| USE-02 | The application must be responsive on tablet screens                                                             |
| USE-03 | Loading states must be shown for all async operations                                                            |
| USE-04 | Error messages must be user-friendly and actionable (not raw error codes)                                        |
| USE-05 | The analysis dashboard must be navigable without reading documentation                                           |
| USE-06 | Accessibility: the application must meet WCAG 2.1 AA standards for keyboard navigation and screen reader support |
