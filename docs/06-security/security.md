# Security

## Overview

SiraMap handles sensitive personal data — resumes contain full professional histories, contact information, and career details. Security is not an afterthought; it is designed into every layer of the system from day one.

This document defines the security model, controls, and standards that apply across the entire platform.

---

## Threat Model

### Assets to Protect

| Asset                           | Sensitivity | Risk if Compromised                             |
| ------------------------------- | ----------- | ----------------------------------------------- |
| Resume files                    | HIGH        | Full PII exposure, reputational damage          |
| Candidate profiles (structured) | HIGH        | Career data, skill intelligence                 |
| User credentials                | HIGH        | Account takeover                                |
| Analysis results                | MEDIUM      | Career intelligence, competitive sensitivity    |
| Job descriptions                | LOW         | Mostly public data, but user context is private |
| Application logs                | MEDIUM      | Must not contain PII                            |
| LLM prompts and outputs         | MEDIUM      | May contain resume fragments                    |

### Threat Actors

| Actor                  | Motivation                   | Attack Surface                     |
| ---------------------- | ---------------------------- | ---------------------------------- |
| External attacker      | Data theft, credential theft | Public API endpoints, file upload  |
| Malicious user         | Access other users' data     | API authorisation bypass           |
| Malicious uploader     | Prompt injection via resume  | Document processing pipeline       |
| Compromised dependency | Supply chain attack          | Build pipeline, npm/PyPI packages  |
| Insider (accidental)   | Logging sensitive data       | Application logging, error reports |

---

## Authentication

### Implementation

- Passwords hashed with **bcrypt** (cost factor ≥ 12) via `passlib`
- Never store or log plaintext passwords
- **JWT** access tokens (short-lived: 15 minutes)
- **Refresh tokens** (7 days) stored as HTTP-only, Secure, SameSite=Strict cookies
- Token **blocklist** in Redis for logout and account deletion invalidation

### Login Security

- Generic error message on failed login: "Invalid credentials" — never reveal whether email exists
- Rate limiting on login endpoint: 5 attempts per IP per minute, then 429
- Account lockout: not implemented at MVP (rate limiting sufficient); reviewed for post-MVP

### Password Reset

- Reset token: cryptographically random 32-byte token, hashed before storage
- Expiry: 1 hour
- Single use: token invalidated immediately on use
- Email enumeration prevention: success response regardless of whether email exists

---

## Authorisation

All resources are user-scoped. There is no concept of shared or public resources at MVP.

### Rules

```
User can only access:
  - Their own resumes and resume versions
  - Their own job profiles
  - Their own analyses, gaps, recommendations

Every repository query includes user_id filter:
  WHERE user_id = :current_user_id AND deleted_at IS NULL
```

### Implementation Pattern

```python
# Every service method enforces ownership
async def get_analysis(analysis_id: UUID, current_user: User) -> Analysis:
    analysis = await analysis_repo.get(analysis_id)
    if analysis is None or analysis.user_id != current_user.id:
        raise NotFoundError("ANALYSIS_001", "Analysis not found")
        # Returns 404 — not 403 — to avoid confirming resource existence
```

Returning 404 instead of 403 when a resource belongs to another user prevents enumeration attacks.

---

## Transport Security

- All traffic over **TLS 1.2+** (TLS 1.3 preferred)
- HSTS header enforced: `Strict-Transport-Security: max-age=31536000; includeSubDomains`
- Cloudflare handles TLS termination in production (always-on HTTPS)
- Internal service-to-service communication within Docker Compose is on a private network — no public exposure

---

## File Upload Security

Resume file uploads are a significant attack surface. Controls applied:

| Control               | Implementation                                                                                    |
| --------------------- | ------------------------------------------------------------------------------------------------- |
| Type validation       | Magic byte check (not extension), allowlist: PDF, DOCX, TXT                                       |
| Size limit            | Hard limit: 10 MB, enforced before processing begins                                              |
| Filename sanitisation | User-supplied filename is never used; system-generated UUID key used for storage                  |
| Storage isolation     | Files stored in object storage, never served directly — accessed only by backend workers          |
| Malware scanning      | ClamAV scan (post-MVP; flagged for Phase 8)                                                       |
| Content isolation     | File content is never directly injected into LLM prompts — goes through extraction pipeline first |

---

## API Security

### Input Validation

Every API endpoint validates input with Pydantic:

- `extra="forbid"` on all request models — unknown fields rejected
- UUID format validated on all ID parameters
- String length limits enforced
- HTML/script content sanitised before storage

### Rate Limiting

| Endpoint               | Limit            |
| ---------------------- | ---------------- |
| `POST /auth/login`     | 5/min per IP     |
| `POST /auth/register`  | 10/min per IP    |
| `POST /resumes/upload` | 10/hour per user |
| `POST /analyses`       | 20/hour per user |
| All other endpoints    | 100/min per user |

Implemented via Redis-backed rate limiter (e.g. `slowapi` for FastAPI).

### CORS

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],  # explicit, not wildcard
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "PATCH"],
    allow_headers=["Authorization", "Content-Type"],
)
```

Wildcard origins (`*`) are never used.

### Security Headers

Applied via middleware on all responses:

```
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: camera=(), microphone=(), geolocation=()
Content-Security-Policy: default-src 'self'; ...
```

---

## Secrets Management

| Context           | Method                         |
| ----------------- | ------------------------------ |
| Local development | `.env` file (gitignored)       |
| CI/CD             | GitHub Actions Secrets         |
| Production        | Cloud provider secrets manager |

Rules:

- No secrets in source code, ever
- No secrets in container images
- No secrets in logs
- `SecretStr` (Pydantic) used for all secret-typed config values — prevents accidental serialisation

---

## Dependency Security

- Python packages: pinned exact versions in `pyproject.toml`
- Node packages: pinned in `pnpm-lock.yaml`
- `pip-audit` runs in CI on every push (Python vulnerability scanning)
- `pnpm audit` runs in CI on every push (Node vulnerability scanning)
- Dependabot enabled for automated dependency update PRs

---

## Encryption at Rest

| Data                          | Encryption                                                     |
| ----------------------------- | -------------------------------------------------------------- |
| PostgreSQL data               | Encrypted at OS/disk level (cloud provider managed encryption) |
| Object storage (resume files) | Server-side encryption enabled (SSE-S3 or SSE-C)               |
| Redis                         | In-memory only; no persistent sensitive data                   |
| Backups                       | Encrypted with AES-256 before storage                          |

Database-level column encryption for PII fields (e.g. email) is evaluated for post-MVP. At MVP, OS-level disk encryption provides the baseline.

---

## Incident Response

### Severity Levels

| Level         | Definition                                              | Response Time        |
| ------------- | ------------------------------------------------------- | -------------------- |
| P0 — Critical | Active breach, data exfiltration, credential compromise | Immediate (< 1 hour) |
| P1 — High     | Suspected unauthorised access, service compromise       | < 4 hours            |
| P2 — Medium   | Vulnerability discovered, no confirmed exploitation     | < 24 hours           |
| P3 — Low      | Security improvement, informational finding             | Next sprint          |

### Response Steps (P0/P1)

1. Isolate affected service (take offline if necessary)
2. Revoke all active sessions (flush JWT blocklist)
3. Preserve logs for forensic analysis
4. Assess scope of exposure
5. Notify affected users if PII was exposed
6. Post-incident review within 48 hours

---

## Security Checklist (Pre-Launch)

- [ ] All endpoints require authentication (except `/auth/*` and `/health`)
- [ ] All user-owned resources enforce `user_id` ownership checks
- [ ] File upload validates type (magic bytes), size, and sanitises filename
- [ ] Rate limiting active on all public endpoints
- [ ] CORS configured to allowlist only (no wildcards)
- [ ] Security headers applied on all responses
- [ ] No secrets in codebase or container images
- [ ] TLS enforced in production
- [ ] Dependency vulnerability scan passing in CI
- [ ] Prompt injection mitigation in place (see `ai-safety.md`)
- [ ] Error messages do not leak internal details
- [ ] PII excluded from application logs

---

## Related Documents

- [`privacy.md`](./privacy.md) — user data rights and retention policy
- [`pii-handling.md`](./pii-handling.md) — specific PII controls
- [`ai-safety.md`](./ai-safety.md) — prompt injection and AI-specific security
- [`../05-architecture/infrastructure.md`](../05-architecture/infrastructure.md) — deployment security controls
