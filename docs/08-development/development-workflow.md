# Development Workflow

## Overview

This document defines how development work is structured day-to-day: branching strategy, commit conventions, PR process, local development setup, and the specific habits that keep an AI-heavy project from drifting in quality.

---

## Getting Started (Local Setup)

### Prerequisites

```
Git
Docker Desktop
Node.js 20+ (for frontend)
Python 3.12+ (for backend, optional if using Docker exclusively)
pnpm (frontend package manager)
```

### First-time Setup

```bash
# 1. Clone the repository
git clone https://github.com/your-org/siramap.git
cd siramap

# 2. Copy environment template
cp .env.example .env
# Edit .env — fill in OPENAI_API_KEY and generate secrets

# 3. Start all services
docker-compose up --build

# 4. Apply database migrations (first time only)
docker-compose exec api alembic upgrade head

# 5. Verify everything is running
curl http://localhost:8000/health  # → {"status": "ok"}
open http://localhost:3000         # → frontend
```

### Service URLs (Local)

| Service            | URL                        |
| ------------------ | -------------------------- |
| Frontend           | http://localhost:3000      |
| API                | http://localhost:8000      |
| API Docs (Swagger) | http://localhost:8000/docs |
| MinIO Console      | http://localhost:9001      |
| PostgreSQL         | localhost:5432             |
| Redis              | localhost:6379             |

---

## Branching Strategy

```
main
  └── Always deployable. Protected branch.
      All merges via PR only. CI must pass.

feature/phase-X-description
  └── Branch per feature or milestone group.
      Example: feature/phase-1-auth
               feature/phase-2-resume-parsing
               feature/phase-4-matching-engine

fix/short-description
  └── For bug fixes discovered after a phase is complete.

eval/description
  └── For evaluation dataset construction and benchmark work.
      These branches may touch data/ files only.
```

---

## Commit Conventions

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <short description>

Types:
  feat      New feature or component
  fix       Bug fix
  docs      Documentation changes only
  test      Adding or updating tests
  eval      Evaluation dataset or metric changes
  refactor  Code restructuring without behaviour change
  chore     Build, CI, dependency, config changes
  perf      Performance improvements

Scopes (optional):
  auth, resume, job, matching, gap, rec, pipeline, api, frontend, db, infra, eval

Examples:
  feat(resume): add OCR fallback for scanned PDFs
  fix(matching): correct graph inference weight for implies edges
  eval(matching): add 10 semantic similarity test cases to benchmark
  docs(security): add prompt injection defence documentation
  chore(deps): pin openai to 1.35.0
```

---

## Pull Request Process

### Before Opening a PR

```
□ Code passes linter: ruff check . (Python) / pnpm lint (TypeScript)
□ Code passes type checker: mypy app/ / pnpm type-check
□ Relevant tests pass: pytest tests/unit/ / pnpm test (if tests exist for this change)
□ If AI component changed: evaluation run shows no regression
□ No secrets, PII, or real resume data in the diff
□ No commented-out code
□ Migrations included if schema changed
```

### PR Description Template

```markdown
## What

Brief description of what this PR does.

## Why

Why this change is needed (links to milestone or issue).

## How

Key implementation decisions made, if non-obvious.

## Evaluation Impact

If AI components changed:

- Before: [metric: value]
- After: [metric: value]

## Checklist

- [ ] Linter passing
- [ ] Type checker passing
- [ ] Relevant tests passing
- [ ] No secrets in diff
- [ ] Migrations included (if applicable)
- [ ] Evaluation regression check (if AI components changed)
```

---

## Working Through a Phase

Recommended approach for each phase:

### 1. Read Before You Build

Read the relevant documentation sections before writing any code:

- The phase's section in `roadmap.md`
- The relevant docs (e.g. for Phase 2: `resume-intelligence.md`, `resume-schema.md`, `ai-pipeline.md`)
- The milestone exit conditions in `milestones.md`

Understanding what you are building before building it saves significant rework.

---

### 2. Build Skeleton First

Start with the minimal working version — no edge cases, no optimisations, no polish. Get the happy path working end-to-end first.

```
Phase 2 example:
  Day 1: PDF text extraction working → writes to DB
  Day 2: Basic LLM extraction → valid JSON output
  Day 3: Celery task plumbed in → async pipeline works
  Day 4: Edge cases, error handling, OCR fallback
  Day 5: Evaluation, tuning, milestone verification
```

---

### 3. Evaluate Before Moving On

For any phase that touches AI components: run evaluation before declaring the phase complete. Do not move to the next phase with unresolved quality issues — they compound.

```bash
# Run evaluation for current pipeline state
python -m evaluation.run_benchmark \
  --dataset data/evaluation/benchmark/v1/ \
  --output data/evaluation/reports/phase_X_complete.json

# Review the report
cat data/evaluation/reports/phase_X_complete.json | python -m json.tool
```

---

### 4. Tag the Phase

When all milestones for a phase are verified:

```bash
git tag phase-X-complete
git push origin phase-X-complete
```

This creates a permanent reference point in git history.

---

## Prompt Management

Prompts are code. They are version-controlled, reviewed in PRs, and evaluated on change.

```
apps/api/app/intelligence/prompts/
├── resume_extraction_v1.py
├── jd_extraction_v1.py
├── gap_explanation_v1.py
└── recommendation_v1.py
```

Prompt versioning convention:

- Every prompt file is named with a version suffix
- When a prompt changes significantly, create a new versioned file (not an edit in place)
- The active prompt version is set in `config.py`
- Analysis records store the prompt version used — for debugging regressions

---

## Evaluation as a Development Habit

Every time you change a prompt, a model, the taxonomy, or the matching engine:

1. Run the evaluation suite
2. Compare to the last committed baseline
3. If metrics improve: commit the new baseline report
4. If metrics regress: investigate and fix before proceeding

This is not optional — it is the only way to know whether a change made the system better or worse.

---

## Debugging AI Issues

When an analysis produces wrong output, debug in this order:

```
1. Check the raw extracted profile
   → Was the relevant skill extracted at all?
   → Was the evidence strength correct?

2. Check skill normalisation
   → Was the skill correctly mapped to a canonical name?
   → Is there a variant in the taxonomy that covers this case?

3. Check the matching signals
   → Which signals fired?
   → Were the signal scores reasonable?
   → Did the relationship graph contribute?

4. Check the gap classification
   → Was the severity correct given the alignment score?

5. Check the explanation prompt
   → Was the structured data fed into the prompt accurate?
   → Did the LLM fabricate anything?

Work from structured data backward to source — not from LLM output backward.
```

---

## Environment Variables Reference

```bash
# Never commit actual values — use .env.example as the template

DATABASE_URL           # PostgreSQL connection string
REDIS_URL              # Redis connection string
OBJECT_STORAGE_*       # MinIO / S3 config
OPENAI_API_KEY         # LLM and embeddings
JWT_SECRET             # Must be 64+ random characters
ENVIRONMENT            # development | staging | production
LOG_LEVEL              # debug | info | warning | error
SENTRY_DSN             # Only required in staging/production
```

---

## Code Quality Standards

| Tool                     | Command              | When                |
| ------------------------ | -------------------- | ------------------- |
| `ruff` (Python linter)   | `ruff check .`       | Before every commit |
| `mypy` (Python types)    | `mypy app/`          | Before every PR     |
| `pytest` (Python tests)  | `pytest tests/unit/` | Before every PR     |
| `ESLint` (TypeScript)    | `pnpm lint`          | Before every commit |
| `tsc` (TypeScript types) | `pnpm type-check`    | Before every PR     |
| `pip-audit` (security)   | `pip-audit`          | Weekly + in CI      |

---

## Related Documents

- [`roadmap.md`](./roadmap.md) — phases and learning objectives
- [`milestones.md`](./milestones.md) — specific exit conditions per phase
- [`deployment-plan.md`](./deployment-plan.md) — Phase 8 deployment procedures
- [`../05-architecture/infrastructure.md`](../05-architecture/infrastructure.md) — Docker Compose setup
