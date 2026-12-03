# Milestones

## Overview

Milestones are concrete, verifiable checkpoints within each phase. Unlike broad phase goals, each milestone has a specific, binary exit condition: either it is demonstrably true or it is not.

Milestones serve as the unit of progress tracking. They are not estimates — they are definitions of "done."

---

## How to Use This Document

Work through each milestone in sequence. Mark it complete only when the exit condition is fully satisfied — not when you believe it is probably working. Verify.

---

## Phase 0 — Product Research

| ID   | Milestone                       | Exit Condition                                                          |
| ---- | ------------------------------- | ----------------------------------------------------------------------- |
| M0.1 | Competitor analysis complete    | 5 tools documented with feature comparison table written                |
| M0.2 | Problem differentiation defined | Can state in one paragraph what SiraMap does that no existing tool does |
| M0.3 | MVP scope locked                | Explicit in/out scope list agreed; `product-scope.md` written           |
| M0.4 | Tech stack confirmed            | Stack decision documented with rationale in system-architecture.md      |
| M0.5 | Documentation complete          | All 8 doc sections written and internally consistent                    |

---

## Phase 1 — Technical Foundations

| ID   | Milestone                | Exit Condition                                                                           |
| ---- | ------------------------ | ---------------------------------------------------------------------------------------- |
| M1.1 | Docker Compose running   | `docker-compose up` starts all 6 services with zero errors                               |
| M1.2 | Database schema deployed | Alembic migrations run cleanly; `users`, `resumes`, `resume_versions` tables exist       |
| M1.3 | User registration works  | `POST /auth/register` creates user with hashed password; confirmed via DB check          |
| M1.4 | Login and JWT works      | `POST /auth/login` returns valid access token; protected endpoint returns 401 without it |
| M1.5 | File upload works        | `POST /resumes/upload` stores file in MinIO; record created in `resume_versions` table   |
| M1.6 | Frontend shell works     | User can register, log in, see dashboard, upload a file — all without errors             |
| M1.7 | CI pipeline passing      | GitHub Actions: lint + type check + tests all green on PR to main                        |

---

## Phase 2 — Document Intelligence

| ID   | Milestone                           | Exit Condition                                                                     |
| ---- | ----------------------------------- | ---------------------------------------------------------------------------------- |
| M2.1 | PDF text extraction works           | Upload test PDF → extract readable text from at least 95% of content               |
| M2.2 | DOCX extraction works               | Upload test DOCX → extract readable text from at least 95% of content              |
| M2.3 | OCR fallback works                  | Upload scanned PDF (image-only) → OCR extracts recognisable text                   |
| M2.4 | LLM extraction returns valid schema | 10 test resumes parsed → all 10 produce valid CandidateProfile JSON                |
| M2.5 | Skill normalisation works           | "ReactJS" → "React", "PostgreSQL Database" → "PostgreSQL" confirmed on 20 cases    |
| M2.6 | Celery pipeline works               | Upload resume → job queued → worker processes → status updates to `complete` in DB |
| M2.7 | Extraction quality passes threshold | Run unit evaluation: skill extraction F1 ≥ 0.82 on evaluation cases                |
| M2.8 | Frontend status polling works       | User sees progress indicator during parsing; dashboard updates when complete       |

---

## Phase 3 — Job Intelligence

| ID   | Milestone                                  | Exit Condition                                                     |
| ---- | ------------------------------------------ | ------------------------------------------------------------------ |
| M3.1 | JD text input works                        | Paste JD text → creates job_profile record → extraction job queued |
| M3.2 | JD extraction produces valid schema        | 10 test JDs → all 10 produce valid JobProfile JSON                 |
| M3.3 | Required vs preferred classification works | 20 JD test cases → classification accuracy ≥ 0.85                  |
| M3.4 | Seniority inference works                  | 10 JD test cases with known seniority → ≥ 8 correctly classified   |
| M3.5 | Frontend JD preview works                  | User sees structured requirement profile after JD is processed     |

---

## Phase 4 — Matching Engine

| ID   | Milestone                             | Exit Condition                                                                        |
| ---- | ------------------------------------- | ------------------------------------------------------------------------------------- |
| M4.1 | Embeddings generated and stored       | Parse resume → embedding records in `embeddings` table via pgvector                   |
| M4.2 | Direct canonical match works          | "Python" in candidate matches "Python" in job as `strong` on 100% of direct cases     |
| M4.3 | Graph inference works                 | "PostgreSQL" in candidate matches "SQL" in job as `partial` on all 5 graph test cases |
| M4.4 | Semantic matching works               | TC-SEM test cases: ≥ 3/4 produce correct alignment classification                     |
| M4.5 | Signal fusion produces correct output | Full matching evaluation on benchmark: alignment accuracy ≥ 0.78                      |
| M4.6 | Hallucination rate within target      | Missing skills classified as strong/moderate: < 2% on evaluation set                  |
| M4.7 | Analysis pipeline end-to-end          | Submit analysis → matching runs async → `skill_matches` populated in DB               |

---

## Phase 5 — Evidence Engine

| ID   | Milestone                         | Exit Condition                                                                       |
| ---- | --------------------------------- | ------------------------------------------------------------------------------------ |
| M5.1 | Gap severity classification works | 20 test cases: severity classification accuracy ≥ 0.80                               |
| M5.2 | Gap type classification works     | Absent vs under_represented vs implicit: type accuracy ≥ 0.80 on test cases          |
| M5.3 | Priority scoring works            | HIGH gaps scored higher than MEDIUM, MEDIUM higher than LOW — confirmed on benchmark |
| M5.4 | LLM explanations generated        | All gaps for benchmark case receive non-empty explanation text                       |
| M5.5 | Explanation grounding verified    | Manual review of 20 explanations: 0 contain fabricated evidence                      |
| M5.6 | Gap detection F1 passes threshold | Overall gap detection F1 ≥ 0.78 on evaluation benchmark                              |

---

## Phase 6 — Recommendation Engine

| ID   | Milestone                                  | Exit Condition                                                                        |
| ---- | ------------------------------------------ | ------------------------------------------------------------------------------------- |
| M6.1 | 4 recommendation types generated correctly | Each gap type routes to the correct recommendation template on 20 test cases          |
| M6.2 | Honesty compliance at 100%                 | All absent-gap recs include honesty note: automated check passes on entire benchmark  |
| M6.3 | Priority ordering correct                  | HIGH recs listed before MEDIUM before LOW in all test analyses                        |
| M6.4 | Human review passed                        | Engineering team reviews 10 full analyses: no fabricated recommendations found        |
| M6.5 | Full analysis pipeline works end-to-end    | Upload resume → paste JD → analysis completes → full dashboard renders with real data |
| M6.6 | Dashboard UI complete                      | Alignment summary, skill table, gap list, recommendations panel all render correctly  |

---

## Phase 7 — Evaluation

| ID   | Milestone                      | Exit Condition                                                            |
| ---- | ------------------------------ | ------------------------------------------------------------------------- |
| M7.1 | Benchmark dataset v1 complete  | 60 annotated pairs in `data/evaluation/benchmark/v1/`; peer-reviewed      |
| M7.2 | Unit test cases complete       | 30+ normalisation cases, 20+ evidence cases, 40+ matching cases written   |
| M7.3 | Evaluation runner works        | `python -m evaluation.run` produces a valid JSON report                   |
| M7.4 | All MVP metric thresholds pass | Every metric in ai-metrics.md meets or exceeds its target on benchmark v1 |
| M7.5 | CI evaluation gate active      | Merges that regress any metric by > 2% are blocked in GitHub Actions      |
| M7.6 | Baseline report committed      | `data/evaluation/reports/baseline_v1.json` committed to git               |

---

## Phase 8 — Productionisation

| ID   | Milestone                              | Exit Condition                                                                     |
| ---- | -------------------------------------- | ---------------------------------------------------------------------------------- |
| M8.1 | Security checklist complete            | All items in `security.md` pre-launch list checked and verified                    |
| M8.2 | AI safety checklist complete           | All items in `ai-safety.md` pre-launch list checked and verified                   |
| M8.3 | Cloud services provisioned             | Database, object storage, Redis, and compute running in cloud environment          |
| M8.4 | Deployment pipeline works              | Push to `main` → automated deploy → service accessible at public URL               |
| M8.5 | Sentry integrated                      | Backend and frontend errors appearing in Sentry dashboard                          |
| M8.6 | Rate limiting live                     | 5+ requests/min on login endpoint returns 429; confirmed by test                   |
| M8.7 | Account deletion fully works           | Delete account → all files and records removed within 24h; confirmed manually      |
| M8.8 | Performance target met                 | P90 analysis latency < 60s measured on production hardware with 5 concurrent tests |
| M8.9 | First external user completes analysis | Real user (not the development team) completes a full analysis without errors      |

---

## Milestone Review Process

After completing each phase:

1. Read through all milestones for that phase
2. Verify each exit condition is demonstrably true (not "probably working")
3. Write a brief phase completion note in `development-workflow.md`
4. Commit and push with a tag: `phase-X-complete`

This creates a clear record of what was actually built and validated at each stage.

---

## Related Documents

- [`roadmap.md`](./roadmap.md) — full phase descriptions with learning objectives
- [`development-workflow.md`](./development-workflow.md) — day-to-day development process
