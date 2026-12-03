# Roadmap

## Overview

The SiraMap roadmap is organised into nine sequential phases. Each phase has a clear focus, defined deliverables, and a set of skills and components that are learned or built within it. Phases are designed to be completed one at a time — depth before breadth.

The roadmap is not a fixed timeline. It is a structured sequence. Progress depends on learning pace, complexity encountered, and iteration needed on AI quality.

---

## Phase Map

```
Phase 0    Phase 1    Phase 2    Phase 3    Phase 4
Research → Foundation → Resume → Job Intel → Matching
                        Intel

Phase 5    Phase 6    Phase 7    Phase 8
Evidence → Recommend → Evaluate → Productionise
Engine     Engine
```

---

## Phase 0 — Product Research

**Goal:** Understand the problem space deeply before writing a single line of code.

**Focus:** Competitor analysis, problem definition, product differentiation, user understanding.

### Deliverables

- [ ] Competitor analysis: 5–8 existing resume tools documented with strengths and weaknesses
- [ ] Problem definition: clear articulation of what SiraMap solves that others don't
- [ ] User personas: 3–5 distinct user types with specific needs
- [ ] MVP scope: explicit list of what is in and out
- [ ] Tech stack decision: confirmed with rationale

### What You Learn

```
Product thinking
Competitive analysis
Scope definition
Problem-solution fit
```

### Exit Criteria

The product vision is clear enough that any engineer reading the docs would understand what to build and why — without needing further explanation.

---

## Phase 1 — Technical Foundations

**Goal:** Build a working full-stack skeleton with authentication, database, and file upload — before any AI.

**Focus:** Infrastructure, API design, auth, database, frontend shell.

### Deliverables

- [ ] Docker Compose running: Next.js, FastAPI, PostgreSQL, Redis, MinIO
- [ ] Database schema: users, resumes, resume_versions tables with Alembic migrations
- [ ] Authentication: register, login, logout (JWT + refresh tokens)
- [ ] File upload: POST /resumes/upload → store in MinIO → DB record
- [ ] Frontend: login, register, dashboard shell (no real data yet)
- [ ] CI pipeline: lint + type check + basic tests passing on every PR

### What You Learn

```
FastAPI fundamentals
PostgreSQL + SQLAlchemy
Alembic migrations
JWT authentication
File uploads (multipart)
Docker + Docker Compose
Next.js App Router
TypeScript
REST API design
```

### Exit Criteria

A user can register, log in, upload a file, and see it listed in the dashboard. No AI involved yet.

---

## Phase 2 — Document Intelligence

**Goal:** Turn a raw resume file into a structured JSON candidate profile.

**Focus:** Document parsing, LLM structured extraction, skill normalisation, Pydantic schemas.

### Deliverables

- [ ] PDF text extraction (PyMuPDF + pdfplumber)
- [ ] DOCX text extraction (python-docx)
- [ ] OCR fallback for scanned PDFs (pytesseract)
- [ ] Document segmentation (section detection)
- [ ] LLM structured extraction → validated CandidateProfile JSON
- [ ] Skill normalisation against taxonomy lookup table
- [ ] Evidence strength classification
- [ ] Async parse pipeline: Celery task + Redis queue
- [ ] candidate_profiles table populated after parse completes
- [ ] Frontend: show parsing status indicator

### What You Learn

```
PDF/DOCX parsing
OCR
Document segmentation
LLM prompt engineering
Structured outputs / JSON mode
Pydantic schema enforcement
Celery + Redis background jobs
Async polling pattern
```

### Exit Criteria

Upload a PDF resume → wait < 30 seconds → see structured JSON profile in the database with skills, experience, and education correctly extracted and normalised.

---

## Phase 3 — Job Intelligence

**Goal:** Turn a raw job description into a structured requirement profile.

**Focus:** JD parsing, requirement extraction, required vs preferred classification, seniority inference.

### Deliverables

- [ ] JD text input (paste) → LLM extraction → JobProfile JSON
- [ ] Required vs preferred classification with confidence scoring
- [ ] Seniority inference from JD signals
- [ ] job_profiles table populated
- [ ] Frontend: JD input form + extracted profile preview

### What You Learn

```
Information extraction from varied text formats
Classification with LLMs
Confidence scoring
Schema design for requirements
```

### Exit Criteria

Paste any job description → see a structured requirement profile with required skills, preferred skills, seniority, and experience requirements correctly identified.

---

## Phase 4 — Matching Engine

**Goal:** Align a candidate profile against a job requirement profile and produce per-requirement alignment scores.

**Focus:** Hybrid retrieval, embeddings, BM25, skill graph traversal, signal fusion.

### Deliverables

- [ ] Embedding generation for resume experience and project text (OpenAI API → pgvector)
- [ ] Direct canonical skill matching
- [ ] Skill relationship graph traversal (PostgreSQL → SQL inference)
- [ ] Semantic similarity via pgvector cosine search
- [ ] Lexical similarity via BM25
- [ ] Signal fusion with configurable weights
- [ ] Alignment classification: strong / moderate / partial / missing
- [ ] skill_matches table populated per analysis
- [ ] Unit evaluation: matching accuracy ≥ target thresholds

### What You Learn

```
Vector embeddings
Cosine similarity
pgvector
BM25 / TF-IDF
Hybrid retrieval
Ranking algorithms
Signal fusion
```

### Exit Criteria

Given a candidate profile and a job profile, the matching engine produces correct alignment classifications on ≥ 78% of the benchmark evaluation cases.

---

## Phase 5 — Evidence Engine

**Goal:** Classify evidence gaps and build the gap analysis output.

**Focus:** Gap severity classification, evidence type detection, gap prioritisation, LLM explanation generation.

### Deliverables

- [ ] Gap severity classification (critical / significant / moderate / minor)
- [ ] Gap type classification (absent / under_represented / implicit_only / experience_gap)
- [ ] Priority score computation
- [ ] LLM explanation generation (grounded on structured data only)
- [ ] gap_results table populated per analysis
- [ ] Hallucination validation gate on explanation outputs
- [ ] Evaluation: gap detection F1 ≥ target threshold

### What You Learn

```
Multi-dimensional classification
Priority scoring
Grounded LLM generation
Hallucination detection
Evidence reasoning
```

### Exit Criteria

For a known benchmark case, the gap analysis correctly identifies all missing and under-represented requirements with explanations that accurately describe the evidence state.

---

## Phase 6 — Recommendation Engine

**Goal:** Generate prioritised, honest, actionable recommendations from the gap analysis.

**Focus:** Recommendation type routing, honesty constraint enforcement, before/after improvement suggestions.

### Deliverables

- [ ] 4 recommendation types implemented (genuine gap, improve representation, implicit naming, experience depth)
- [ ] Honesty notes present on all absent-gap recommendations
- [ ] Priority ordering: HIGH → MEDIUM → LOW
- [ ] recommendations table populated per analysis
- [ ] Before/after improvement suggestion generation (for under-represented gaps)
- [ ] Honesty compliance rate: 100% on evaluation set
- [ ] Full analysis dashboard: alignment summary + gap list + recommendations panel

### What You Learn

```
Template-based generation
Business rule enforcement in AI pipelines
Quality constraint implementation
Full-stack feature integration
```

### Exit Criteria

A complete analysis — from resume upload to recommendations — works end-to-end. The dashboard shows alignment, gaps, and prioritised recommendations. A human reviewer confirms recommendations are honest and relevant.

---

## Phase 7 — Evaluation

**Goal:** Measure pipeline quality rigorously. Build confidence that the system works before productionising.

**Focus:** Benchmark dataset construction, metric implementation, evaluation automation, result analysis.

### Deliverables

- [ ] Benchmark dataset v1: 60 annotated (resume, JD, labels) pairs
- [ ] Unit test cases: skill normalisation (30+), evidence classification (20+), matching (40+)
- [ ] Evaluation runner: automated metric computation against benchmark
- [ ] All MVP metric targets achieved (see ai-metrics.md thresholds)
- [ ] CI integration: evaluation runs on every PR touching AI components
- [ ] Evaluation report format: JSON with full metric breakdown
- [ ] Baseline report committed to git

### What You Learn

```
ML evaluation methodology
Precision, recall, F1
Confusion matrices
Benchmark design
Regression testing for AI
```

### Exit Criteria

All MVP metric thresholds pass on the benchmark dataset. The CI pipeline blocks merges that cause regressions. A written evaluation report documents current system quality.

---

## Phase 8 — Productionisation

**Goal:** Make the system production-ready: hardened, monitored, deployed, and maintainable.

**Focus:** Security hardening, cloud deployment, monitoring, CI/CD, performance, data management.

### Deliverables

- [ ] All security checklist items complete (security.md pre-launch list)
- [ ] All AI safety checklist items complete (ai-safety.md pre-launch list)
- [ ] Cloud deployment: frontend + API + workers + database + object storage
- [ ] CI/CD pipeline: test → build → deploy on merge to main
- [ ] Error tracking: Sentry integrated for backend and frontend
- [ ] Structured logging: all services using JSON structured logs
- [ ] Rate limiting: active on all public endpoints
- [ ] Health checks: all services expose GET /health
- [ ] Database backups: automated daily
- [ ] Privacy: account deletion fully functional and tested
- [ ] Performance: P90 analysis latency < 60 seconds confirmed on production hardware

### What You Learn

```
Cloud deployment
CI/CD pipelines
Application monitoring
Error tracking
Production security
Database backup and recovery
Performance profiling
```

### Exit Criteria

The application is live, accessible at a public URL, monitored, and the first external user can complete a full analysis without errors.

---

## Post-MVP Directions

After Phase 8, the platform can grow in several directions:

| Direction                    | What It Adds                                        |
| ---------------------------- | --------------------------------------------------- |
| Resume version comparison    | Delta view between v1 and v2 analyses               |
| Persistent candidate profile | Profile that outlives individual resumes            |
| Multi-role comparison        | Side-by-side alignment for 2–3 jobs                 |
| Learning recommendations     | Courses and projects mapped to skill gaps           |
| Agentic pipeline             | Specialised sub-agents for each analysis step       |
| Knowledge graph              | Graph database for skill relationships at scale     |
| B2B / API                    | Career coaching integrations, bootcamp partnerships |

---

## Related Documents

- [`milestones.md`](./milestones.md) — specific milestone checkpoints per phase
- [`development-workflow.md`](./development-workflow.md) — how to work through the phases day-to-day
- [`deployment-plan.md`](./deployment-plan.md) — Phase 8 deployment procedures
