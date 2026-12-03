# System Architecture

## Overview

SiraMap is a monorepo multi-service application. The system separates concerns across distinct layers: presentation, API, intelligence pipeline, background processing, and storage. Each layer is independently deployable and scalable.

> **Status:** This document describes a proposed target architecture, not the current implementation. The repository currently has a TypeScript/Express API scaffold and a Vite web-app scaffold; AI, worker, and shared packages are incomplete. Reconcile the proposed Next.js/FastAPI/Celery stack below with the actual workspace before using it as an implementation contract.

---

## Architecture Diagram

```
                        ┌─────────────────────────────┐
                        │          Internet            │
                        └──────────────┬──────────────┘
                                       │
                        ┌──────────────▼──────────────┐
                        │     Cloudflare / CDN         │
                        │  (TLS termination, WAF,      │
                        │   static asset caching)      │
                        └──────────────┬──────────────┘
                                       │
                        ┌──────────────▼──────────────┐
                        │       Next.js Frontend       │
                        │   (SSR + Client Components)  │
                        │   TypeScript · Tailwind CSS  │
                        └──────────────┬──────────────┘
                                       │ HTTPS / REST
                        ┌──────────────▼──────────────┐
                        │        API Gateway           │
                        │  Authentication · Rate Limit │
                        │  Request validation          │
                        └──────────────┬──────────────┘
                                       │
          ┌────────────────────────────┼────────────────────────────┐
          │                            │                            │
          ▼                            ▼                            ▼
┌──────────────────┐        ┌──────────────────┐        ┌──────────────────┐
│  Resume Service  │        │   Job Service    │        │ Analysis Service │
│                  │        │                  │        │                  │
│ • Upload handler │        │ • JD ingestion   │        │ • Job orchestrat │
│ • File validation│        │ • JD parsing     │        │ • Gap analysis   │
│ • Parse dispatch │        │ • Profile build  │        │ • Recomm. engine │
└────────┬─────────┘        └────────┬─────────┘        └────────┬─────────┘
         │                           │                            │
         └──────────────┬────────────┘                            │
                        │                                         │
                        ▼                                         │
              ┌──────────────────┐                                │
              │   Task Queue     │◄───────────────────────────────┘
              │     Redis        │
              └────────┬─────────┘
                       │
          ┌────────────┼────────────┐
          ▼            ▼            ▼
  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
  │ Parse Worker │ │  AI Worker   │ │Analysis Wrkr │
  │              │ │              │ │              │
  │ • Text extract│ │ • LLM calls  │ │ • Matching   │
  │ • Segment    │ │ • Embeddings │ │ • Gap scoring│
  │ • Extract    │ │ • NLP        │ │ • Rec. gen   │
  └──────┬───────┘ └──────┬───────┘ └──────┬───────┘
         │                │                │
         └────────────────┼────────────────┘
                          │
          ┌───────────────┼───────────────┐
          ▼               ▼               ▼
  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
  │  PostgreSQL  │ │  pgvector    │ │Object Storage│
  │              │ │  (embeddings)│ │ (MinIO/S3)   │
  │ Users        │ │              │ │              │
  │ Resumes      │ │ Resume embeds│ │ Resume files │
  │ Analyses     │ │ JD embeds    │ │              │
  └──────────────┘ └──────────────┘ └──────────────┘
                          │
                          ▼
                 ┌──────────────────┐
                 │    AI Services   │
                 │                  │
                 │ LLM (OpenAI API) │
                 │ Embeddings API   │
                 └──────────────────┘
```

---

## Service Boundaries

| Service               | Responsibility                                       | Technology                    |
| --------------------- | ---------------------------------------------------- | ----------------------------- |
| Frontend              | User interface, routing, auth state                  | Next.js, TypeScript, Tailwind |
| API Gateway / FastAPI | Auth, request validation, routing to services        | FastAPI, Python               |
| Resume Service        | File ingestion, parse job dispatch                   | FastAPI router                |
| Job Service           | JD ingestion and parsing                             | FastAPI router                |
| Analysis Service      | Analysis orchestration, gap and recommendation logic | FastAPI router                |
| Parse Worker          | Document text extraction, LLM structured extraction  | Celery worker                 |
| AI Worker             | LLM calls, embedding generation, NLP                 | Celery worker                 |
| Analysis Worker       | Matching engine, gap analysis, recommendation engine | Celery worker                 |
| PostgreSQL            | Primary persistent data store                        | PostgreSQL 15+ with pgvector  |
| Redis                 | Task queue, job status, session cache                | Redis 7+                      |
| Object Storage        | Resume file storage                                  | MinIO (local), S3/R2 (cloud)  |

---

## Request Flow — Resume Analysis

```
1. POST /api/resumes/upload
   → API validates file, stores in object storage
   → Creates resume_version record (status: pending)
   → Queues parse job → returns 202 Accepted + job_id

2. Parse Worker picks up job
   → Extracts text from file
   → Calls AI Worker (LLM extraction)
   → Normalises skills
   → Stores candidate_profile in PostgreSQL
   → Updates resume_version status: complete

3. POST /api/analyses
   → API validates request (resume_version_id + job_profile_id)
   → Queues analysis job → returns 202 Accepted + analysis_id

4. Analysis Worker picks up job
   → Loads candidate profile from PostgreSQL
   → Loads job profile from PostgreSQL
   → Runs matching engine
   → Runs gap analysis
   → Generates recommendations (LLM explanation calls via AI Worker)
   → Stores full analysis in PostgreSQL
   → Updates analysis status: complete

5. GET /api/analyses/{analysis_id}
   → Returns full analysis result from PostgreSQL
   → Frontend renders dashboard
```

---

## Communication Patterns

| Pattern                                  | Used For                                          |
| ---------------------------------------- | ------------------------------------------------- |
| Synchronous HTTP (REST)                  | Frontend ↔ API, file uploads, result retrieval    |
| Asynchronous task queue (Celery + Redis) | All heavy processing: parsing, AI calls, analysis |
| Polling (GET /api/jobs/{id}/status)      | Frontend checks job completion                    |
| Direct PostgreSQL read                   | Workers reading and writing structured data       |
| Object storage SDK (boto3 / S3 client)   | Workers reading resume files                      |
| External HTTP (OpenAI API)               | AI Worker → LLM and embeddings                    |

---

## Deployment Environments

| Environment | Purpose                                     | Infrastructure                       |
| ----------- | ------------------------------------------- | ------------------------------------ |
| Local       | Development and testing                     | Docker Compose (all services)        |
| Staging     | Integration testing, pre-release validation | Cloud (same as production, isolated) |
| Production  | Live user traffic                           | Cloud (see infrastructure.md)        |

---

## Technology Decisions Summary

| Decision           | Choice           | Rationale                               |
| ------------------ | ---------------- | --------------------------------------- |
| Backend language   | Python           | Required for ML/NLP ecosystem           |
| API framework      | FastAPI          | Async, Pydantic-native, fast            |
| Frontend framework | Next.js          | SSR, TypeScript, production-ready       |
| Primary DB         | PostgreSQL       | Relational + JSONB + pgvector in one    |
| Queue              | Redis + Celery   | Mature, battle-tested, Python-native    |
| File storage       | S3-compatible    | Decoupled from DB, scalable, deleteable |
| AI provider        | OpenAI API (MVP) | Quality, structured output support      |
| Embeddings storage | pgvector         | Avoids separate vector DB at MVP        |

---

## Related Documents

- [`backend-architecture.md`](./backend-architecture.md) — FastAPI service structure and patterns
- [`frontend-architecture.md`](./frontend-architecture.md) — Next.js structure and patterns
- [`ai-pipeline.md`](./ai-pipeline.md) — detailed AI processing pipeline
- [`database-design.md`](./database-design.md) — PostgreSQL design, migrations, pooling
- [`infrastructure.md`](./infrastructure.md) — Docker Compose, cloud deployment, CI/CD
