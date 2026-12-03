# Value Proposition

## Core Value Statement

> SiraMap turns a resume and a job description into a structured, evidence-based career diagnosis — telling candidates not just where they fall short, but why, and what to do about it.

---

## The Fundamental Differentiator

Other tools tell candidates what to change. SiraMap explains what the evidence actually supports — for a specific role, at this moment in the candidate's career.

| Dimension            | Typical Resume Tool            | SiraMap                                                           |
| -------------------- | ------------------------------ | ----------------------------------------------------------------- |
| Input                | Resume only                    | Resume + specific job description                                 |
| Analysis unit        | Document quality               | Evidence per requirement                                          |
| Output               | Generic score / suggestions    | Role-specific gap analysis                                        |
| Recommendation basis | Template or keyword frequency  | Actual evidence strength                                          |
| Honesty constraint   | None (may suggest fabrication) | Never fabricates; improves representation                         |
| Explanation          | "Add Docker to skills section" | "Docker is required; no evidence found in experience or projects" |

---

## Value by User Job-to-Be-Done

### Job 1 — Understand fit before applying

**Old way:** Apply and wait for rejection, or guess based on job title familiarity.

**SiraMap way:** Upload resume + paste job description → see a structured alignment map in minutes. Know before you invest time.

---

### Job 2 — Prioritise what to fix

**Old way:** Resume tool returns 15 suggestions with no ranking. Candidate doesn't know where to start.

**SiraMap way:** Recommendations are scored by priority — high (blocks the application), medium (weakens it), low (polish). Candidates spend time on what matters.

---

### Job 3 — Represent existing experience honestly and effectively

**Old way:** Candidate rewrites bullets with action verbs without changing underlying evidence. Looks better, communicates the same.

**SiraMap way:** System identifies where genuine experience is under-represented. Suggests how to describe what actually happened more specifically and with more evidence.

---

### Job 4 — Know what to build or learn next

**Old way:** Career advice articles saying "learn Docker" — without knowing whether Docker is actually the bottleneck for a given candidate's target role.

**SiraMap way:** Gap analysis is grounded in a specific job requirement profile. Candidate knows Docker is a high-priority gap because it is explicitly required by the role and completely absent from their background.

---

### Job 5 — Track progress across resume versions

**Old way:** Update resume, hope it is better, submit.

**SiraMap way:** Re-analyse updated resume against the same job. See which gaps closed, which evidence improved, what still needs work.

---

## Emotional Value

Beyond functional utility, SiraMap addresses a real emotional need:

- Job searching is stressful. Uncertainty about fit amplifies that stress.
- Candidates often feel their qualifications are invisible or misunderstood.
- Receiving specific, honest feedback restores a sense of agency.

SiraMap gives candidates **clarity and direction** — not false confidence, but informed confidence.

---

## What Makes This Hard to Copy

The value proposition is built on technical depth that is difficult to replicate with a simple LLM prompt:

1. **Evidence extraction** — understanding implicit, explicit, and weak signals in unstructured text
2. **Skill normalisation** — mapping `PostgreSQL`, `Postgres`, `PSQL` to the same canonical entity
3. **Skill relationship graph** — knowing that PostgreSQL is evidence of SQL, that FastAPI implies Python
4. **Evidence strength classification** — distinguishing "interested in" from "deployed to production"
5. **Hybrid matching** — combining lexical, semantic, and structural signals rather than one approach
6. **Explainability constraint** — every recommendation must trace back to a specific evidence gap

These are engineering problems, not prompt engineering problems. That depth is the moat.

---

## Positioning Summary

```
SiraMap is for candidates who want career intelligence,
not candidates who want a better-looking document.
```
