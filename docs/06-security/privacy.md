# Privacy

## Overview

SiraMap processes resume data — one of the most personal categories of professional information a person can share. Privacy is treated as a first-class requirement, not a compliance checkbox.

This document defines the privacy principles, data practices, and user rights that govern the platform.

---

## Privacy Principles

### 1. Data Minimisation

Collect only what is necessary for the system to function.

- We do not ask for date of birth, nationality, gender, or demographic information
- We do not track user behaviour beyond what is necessary to deliver the service
- We do not build advertising profiles

### 2. Purpose Limitation

Data collected for analysis is used only for analysis.

- Resume content is used to produce the candidate's own analysis — nothing else
- Resume data is not used to train AI models (see section below)
- Resume data is not shared with employers, recruiters, or third parties

### 3. User Control

Users own their data and can act on it at any time.

- Delete individual files at any time
- Delete individual analyses at any time
- Delete their entire account and all associated data at any time
- No retention after deletion request (hard delete within 24 hours)

### 4. Transparency

Users know what we hold and why.

- Data categories and retention periods are documented here and in the user-facing privacy notice
- Third-party providers used in processing are disclosed

---

## What Data We Collect

| Category            | What                                          | Why                                            |
| ------------------- | --------------------------------------------- | ---------------------------------------------- |
| Account             | Email address, password hash                  | Authentication and account management          |
| Resume files        | PDF, DOCX, or text submitted by user          | Source material for analysis                   |
| Structured profiles | Extracted name, skills, experience, education | Powering the matching and gap analysis         |
| Job descriptions    | Text pasted or uploaded by user               | Input for requirement profile generation       |
| Analysis results    | Alignment scores, gaps, recommendations       | Delivering the product's core output           |
| Usage metadata      | Timestamps, analysis counts, job status       | System operation and debugging                 |
| Error reports       | Stack traces, error codes                     | Debugging (PII excluded — see pii-handling.md) |

---

## What Data We Do NOT Collect

- Demographic information (age, gender, race, nationality)
- Location beyond what the user voluntarily includes in their resume
- Behavioural tracking data (no analytics pixels, no cross-site tracking)
- Device fingerprinting
- Third-party social media data

---

## AI Model Training

**SiraMap will not use user resume content to train AI models.**

This applies to:

- In-house model training
- Fine-tuning base models on user data
- Sharing data with AI providers for training purposes

### External AI Provider Policy

Resume text is sent to OpenAI's API for structured extraction. OpenAI's API does not use API inputs for model training by default (confirmed via their usage policies).

Before any new external AI provider is integrated, their data retention and training data policy must be reviewed and documented. If a provider's policy is inadequate, they are not used.

This policy is disclosed to users in the privacy notice.

---

## Data Retention

| Data Category          | Retention Period                         | Deletion Method                 |
| ---------------------- | ---------------------------------------- | ------------------------------- |
| Resume files           | Until user deletes or account is deleted | Hard delete from object storage |
| Structured profiles    | Until resume version is deleted          | Hard delete from database       |
| Analysis results       | Until user deletes or account is deleted | Hard delete from database       |
| Application logs       | 30 days rolling                          | Automatic log rotation          |
| LLM call logs          | 90 days                                  | Scheduled deletion              |
| Error reports (Sentry) | 90 days                                  | Sentry retention policy         |

There is no indefinite retention of user data. When an account is deleted, all associated data is fully removed within 24 hours.

---

## User Rights

| Right                  | What It Means                            | How to Exercise                             |
| ---------------------- | ---------------------------------------- | ------------------------------------------- |
| Right of access        | See all data held about you              | Account Settings → Export Data (P1 feature) |
| Right to deletion      | Delete all your data and account         | Account Settings → Delete Account           |
| Right to portability   | Download your structured profile as JSON | Account Settings → Export Data (P1 feature) |
| Right to rectification | Correct inaccurate data                  | Re-upload a corrected resume                |

All deletion requests are fulfilled within 24 hours. No exceptions.

---

## Third-Party Services

| Provider                | Purpose                    | Data Shared                          | Policy Link                  |
| ----------------------- | -------------------------- | ------------------------------------ | ---------------------------- |
| OpenAI API              | Structured text extraction | Resume text (no PII fields)          | openai.com/policies          |
| Sentry                  | Error reporting            | Stack traces, error context (no PII) | sentry.io/privacy            |
| Cloudflare              | CDN, WAF, TLS              | IP address, request metadata         | cloudflare.com/privacypolicy |
| Object storage provider | Resume file storage        | Encrypted files                      | Per-provider                 |

No user data is sold. No user data is shared for advertising purposes.

---

## Children's Privacy

SiraMap is a professional career tool intended for adults in the workforce. The platform is not directed at children under 16. If a user under 16 creates an account, it will be deleted upon discovery.

---

## Privacy Notice

A user-facing privacy notice is required before launch. It must cover:

- What personal data is collected
- Why it is collected (legal basis)
- How long it is retained
- Who it is shared with
- User rights and how to exercise them
- Contact information for privacy enquiries

The privacy notice must be accessible from the registration page, footer, and account settings.

---

## Related Documents

- [`pii-handling.md`](./pii-handling.md) — technical controls for PII in the codebase
- [`security.md`](./security.md) — technical security controls
- [`../04-data/data-strategy.md`](../04-data/data-strategy.md) — data categories and flow
