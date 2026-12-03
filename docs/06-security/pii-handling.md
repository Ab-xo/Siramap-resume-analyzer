# PII Handling

## Overview

Resumes are dense with Personally Identifiable Information (PII). This document defines exactly where PII exists in the system, how it flows, and the technical controls that prevent it from leaking into logs, error reports, or AI prompts.

---

## PII Inventory

### Direct PII (highest risk)

| Field         | Location in System                   | Risk                     |
| ------------- | ------------------------------------ | ------------------------ |
| Full name     | Resume file, candidate profile JSON  | Identity                 |
| Email address | User account, resume contact section | Account takeover, spam   |
| Phone number  | Resume contact section               | Direct contact, spam     |
| Home address  | Resume contact section               | Physical privacy         |
| Date of birth | Occasionally in resume               | Discrimination, identity |

### Indirect / Quasi-PII

| Field                           | Location                      | Risk                                  |
| ------------------------------- | ----------------------------- | ------------------------------------- |
| LinkedIn URL                    | Resume contact section        | Profile linkability                   |
| GitHub URL                      | Resume contact section        | Developer identity                    |
| Portfolio URL                   | Resume contact section        | Identity                              |
| Employer names + dates          | Resume experience section     | Employment history, re-identification |
| Educational institution + dates | Resume education section      | Re-identification                     |
| Certifications                  | Resume certifications section | Re-identification                     |

---

## PII Flow Through the System

```
User uploads resume
        ↓
Raw file stored in object storage (encrypted)
PII is in the file — this is the highest concentration
        ↓
Parse worker extracts text
PII enters application memory — never logged
        ↓
LLM extraction call
  Identity fields (name, email, phone, address) ARE extracted
  but are NOT forwarded to downstream analysis prompts
        ↓
Candidate profile stored in PostgreSQL
  profile_json contains identity section with PII fields
  These are returned to the authenticated owner only
        ↓
Matching engine, gap analysis, recommendations
  Operate on SKILLS, EXPERIENCE BULLETS, PROJECT DESCRIPTIONS
  NEVER on identity fields
  Name, email, phone, address are EXCLUDED from all AI prompts
        ↓
Analysis results stored
  No PII in alignment_map, gap_results, or recommendations tables
```

**Key design rule:** Identity PII fields are extracted and stored for the user's own reference. They are never used as inputs to the AI analysis pipeline.

---

## PII in Application Logs

### Rule: No PII in Logs — Ever

Application logs are structured JSON. The following fields are explicitly prohibited in log output:

- Email addresses
- Names
- Phone numbers
- Addresses
- Resume text fragments
- LLM prompt content containing resume extracts
- Analysis results linked to an identifiable user

### Implementation

User IDs in logs are one-way hashed before inclusion:

```python
import hashlib

def anonymise_user_id(user_id: str) -> str:
    """One-way hash of user_id for log correlation without PII."""
    return hashlib.sha256(
        f"{user_id}{settings.log_salt}".encode()
    ).hexdigest()[:16]

# Usage in logger:
logger.info(
    "analysis_started",
    user_ref=anonymise_user_id(str(user.id)),  # not user.id directly
    analysis_id=str(analysis_id)
)
```

This allows log correlation for debugging without exposing the real user ID or any PII.

---

## PII in Error Reports (Sentry)

Sentry receives stack traces and error context. Without controls, exception messages may inadvertently include PII.

### Controls

1. **Before-send filter** — strips known PII patterns from all Sentry events:

```python
def before_send(event, hint):
    # Strip any captured request body (may contain resume text)
    if "request" in event:
        event["request"].pop("data", None)

    # Strip user email from Sentry user context
    if "user" in event:
        event["user"] = {"id": event["user"].get("id")}

    return event

sentry_sdk.init(
    dsn=settings.sentry_dsn,
    before_send=before_send
)
```

2. **No request body capture** — Sentry is configured to not capture raw request bodies, which may contain resume text or JD text.

3. **Exception messages** — developers must not format PII into exception messages (code review enforced).

---

## PII in LLM Prompts

### Resume Extraction Prompts

During extraction, resume text is sent to the LLM. This is necessary and unavoidable. Controls:

- Only the extraction worker sends resume text to the LLM — no other component
- The extracted identity fields (name, email, etc.) are not sent back to the LLM in any subsequent call
- Prompts for gap analysis, recommendation generation, and explanation generation receive only **structured data fields** — canonical skill names, evidence levels, job context sentences. Never raw resume text.

### Job Description Prompts

JD text is sent to the LLM for extraction. Job descriptions are generally public content with no personal information. No additional PII controls are required for JD prompts.

---

## PII in Object Storage

Resume files stored in object storage contain the highest concentration of PII.

Controls:

- Files are stored under system-generated UUID keys (not user-provided filenames)
- Files are not publicly accessible — accessed only via authenticated backend workers using presigned URLs with short TTLs
- Bucket is private; no public-read ACL
- Server-side encryption enabled on the bucket

---

## PII Deletion

When a user requests data deletion:

1. **Resume files** — deleted from object storage immediately (hard delete)
2. **Candidate profiles** — `profile_json` (which contains identity fields) deleted from PostgreSQL
3. **User record** — email, password hash, and all account data deleted from `users` table
4. **Embeddings** — deleted from `embeddings` table (these are derived from resume text)
5. **Analyses and results** — deleted (no PII in these but linked to the user)
6. **Logs** — not retroactively deleted (logs use anonymised user refs, not PII)
7. **Error reports** — not retroactively deleted from Sentry (user PII stripped before send)

Deletion is confirmed to the user via email within 24 hours.

---

## Developer Responsibilities

Every engineer working on SiraMap is responsible for:

| Responsibility                 | Detail                                                      |
| ------------------------------ | ----------------------------------------------------------- |
| No PII in log statements       | Review all `logger.*` calls before merge                    |
| No PII in exception messages   | Never format names/emails into exceptions                   |
| No PII in test fixtures        | Use synthetic names and fake contact data in all test files |
| No PII in screenshots or Slack | Do not share real resume content in team communication      |
| No PII in git history          | Never commit real resume files or user data                 |

---

## Test Data Policy

All test fixtures must use synthetic data:

```python
# Correct — synthetic test data
MOCK_RESUME = {
    "identity": {
        "name": "Alex Chen",           # fictional
        "email": "alex.chen@example.com",  # example.com domain
        "phone": "+1-555-000-0001"     # 555 = known fictional range
    }
}

# Wrong — never use real resume data in tests
```

---

## Related Documents

- [`privacy.md`](./privacy.md) — user rights and retention policy
- [`security.md`](./security.md) — broader security controls
- [`ai-safety.md`](./ai-safety.md) — prompt injection and AI content isolation
- [`../04-data/data-strategy.md`](../04-data/data-strategy.md) — data categories and flow
