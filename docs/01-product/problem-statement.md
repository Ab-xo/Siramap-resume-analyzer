# Problem Statement

## The Surface Problem

Candidates applying for jobs struggle to understand whether their resume effectively communicates their suitability for a specific role. Existing tools offer partial solutions that treat the problem superficially.

---

## What Existing Tools Do

The current landscape of resume tools focuses on:

| Tool Type          | What It Offers                | What It Misses                               |
| ------------------ | ----------------------------- | -------------------------------------------- |
| Resume builders    | Templates, design, formatting | Whether the content is convincing for a role |
| Grammar checkers   | Spelling, tone, readability   | Whether experience is relevant               |
| ATS scanners       | Keyword presence / absence    | Whether evidence behind keywords exists      |
| Generic AI writers | Rewritten bullet points       | Whether rewrites are truthful or relevant    |
| Career coaches     | Human advice                  | Scalability, consistency, availability       |

A typical interaction with a resume tool produces output like:

> "Add more action verbs."

> "Your resume contains 12 of 20 required keywords."

> "ATS Score: 73%"

These outputs tell the candidate _what_ to change but not _why it matters for this specific job_, and not _whether the underlying experience actually supports the claim_.

---

## The Real Problem

A resume is a compressed, imperfect representation of someone's professional history. The hard question is:

> **Does the evidence contained in this resume actually demonstrate that the candidate is suitable for this particular opportunity?**

Consider a real example:

### Job Requirement

```
Machine Learning Engineer

Requirements:
- Python
- Machine Learning
- SQL
- Docker
- AWS
- Experience deploying ML models to production
```

### Candidate Resume

```
Skills: Python, Scikit-learn, Pandas, FastAPI, PostgreSQL
Projects: Machine Learning classification system
```

### Shallow Analysis (keyword matching)

```
Python          ✓  present
Machine Learning ✓  present
SQL             ✗  missing
Docker          ✗  missing
AWS             ✗  missing
```

### Deep Analysis (evidence-based)

```
Python           Strong evidence — used across multiple projects
Machine Learning Strong evidence — demonstrated through project work
SQL              Partial evidence — PostgreSQL implies SQL knowledge
Docker           No evidence — no containerisation found
AWS              No evidence
Model Deployment Ambiguous — FastAPI suggests API exposure
                 but production deployment not demonstrated
```

The difference between these two analyses is significant. The shallow analysis gives the candidate a score. The deep analysis gives the candidate a decision.

---

## Why This Problem Is Hard

### 1. Evidence is implicit

Resumes rarely state skills explicitly and completely. Candidates write:

> "Built predictive analytics application."

A system needs to infer what technologies and competencies this implies — and at what confidence level.

### 2. Skill relationships are non-trivial

PostgreSQL is evidence of SQL knowledge. FastAPI implies Python web development. NumPy implies numerical computing. These relationships are not stored in a keyword list — they require a structured knowledge model.

### 3. Evidence strength varies

There is a meaningful difference between:

- "Interested in machine learning" (weak)
- "Completed online ML course" (low)
- "Used Scikit-learn in a personal project" (moderate)
- "Deployed ML model to production serving 10,000 users" (strong)

A useful system must distinguish these levels.

### 4. Recommendations must not fabricate

Telling a candidate to "add Docker experience" when they have none is dishonest if they cannot support that claim. The system must recommend demonstrating existing skills more clearly — not inventing skills that do not exist.

---

## Consequence of the Unsolved Problem

- Candidates waste time applying to roles they are structurally unprepared for
- Candidates fail to communicate genuine qualifications effectively
- Hiring teams receive resumes that are keyword-optimised but evidence-poor
- Candidates receive no actionable feedback on what to actually build or learn

---

## The Problem SiraMap Solves

SiraMap provides a system that:

1. Understands the actual evidence in a resume — not just keyword presence
2. Maps that evidence against the specific requirements of a target role
3. Explains exactly where the candidate is strong, weak, or misrepresented
4. Recommends actions that are grounded in truth — improve evidence representation, or identify genuine skill gaps

This is not a score. It is a structured, explainable career diagnosis.
