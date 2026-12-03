# Product Overview

## Product Name

**SiraMap** — AI Resume Intelligence Platform

> The platform name reflects career mapping: understanding where a candidate stands today, where a target role sits, and what the path between them looks like.

---

## One-Line Description

An AI-powered platform that converts an unstructured resume into a structured candidate profile and evaluates how well that profile aligns with a specific job opportunity — with evidence-backed explanations and prioritised recommendations.

---

## Product Vision

Most resume tools operate on the surface. They check formatting, count keywords, and suggest generic rewrites. They do not reason about whether the candidate's actual experience demonstrates the competencies the job requires.

SiraMap is built on a different premise:

> A resume is a compressed, imperfect representation of a person's professional experience. The real question is whether the evidence in that document supports the claim that this person can do this job.

The platform answers that question — systematically, transparently, and without fabricating information the candidate does not already have.

---

## Core Product Thesis

The platform answers five questions for every resume-job pair:

| Question                               | What It Produces                           |
| -------------------------------------- | ------------------------------------------ |
| What does the candidate actually have? | Structured candidate profile               |
| What does the job require?             | Structured job requirement profile         |
| Where is the candidate aligned?        | Skill alignment map with evidence strength |
| Where is the evidence weak or missing? | Explainable gap analysis                   |
| What should the candidate do next?     | Prioritised, actionable recommendations    |

---

## What the Platform Is NOT

SiraMap does not compete on:

- Resume templates or design tools
- Generic AI writing assistants
- Grammar correction
- Generic ATS keyword stuffing advice
- Job boards or marketplaces
- LinkedIn automation

These are solved problems with many existing competitors. SiraMap's differentiation is **career intelligence depth**, not surface-level document polish.

---

## Product Intelligence Pipeline

```
Resume (PDF / DOCX / TXT)
        ↓
Document Understanding
        ↓
Information Extraction
        ↓
Candidate Knowledge Model
        ↓
Job Description Input
        ↓
Job Requirement Model
        ↓
Evidence Matching
        ↓
Gap Analysis
        ↓
Explainable Recommendations
        ↓
Analysis Dashboard
```

Each stage is a discrete, testable component — not a single LLM prompt.

---

## MVP Scope

The Minimum Viable Product contains six capabilities:

1. **Authentication** — secure user accounts
2. **Resume Upload & Parsing** — PDF, DOCX, TXT → structured JSON
3. **Job Description Input** — paste or upload → structured requirement profile
4. **Evidence Matching** — align candidate profile against job requirements
5. **Gap Analysis** — identify missing, weak, and partial evidence
6. **Analysis Dashboard** — explainable output with prioritised recommendations

Everything else is post-MVP.

---

## Long-Term Direction

SiraMap is designed to grow into a **Career Intelligence Platform**:

```
Resume
  ↓
Candidate Profile
  ↓
Job Matching
  ↓
Skill Gap Analysis
  ↓
Learning Recommendations
  ↓
Portfolio Recommendations
  ↓
Application Tracking
```

The resume becomes one data source, not the entire system. Over time, the candidate profile accumulates evidence from multiple resumes, projects, and self-assessments.

---

## Related Documents

- [`problem-statement.md`](./problem-statement.md) — the specific problem being solved
- [`target-users.md`](./target-users.md) — who the product is built for
- [`value-proposition.md`](./value-proposition.md) — why users choose SiraMap over alternatives
- [`product-scope.md`](./product-scope.md) — what is in and out of scope
- [`user-journeys.md`](./user-journeys.md) — how users move through the product
