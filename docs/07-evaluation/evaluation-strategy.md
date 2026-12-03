# Evaluation Strategy

## Overview

SiraMap is an AI system, not just a software product. That means "does it work?" cannot be answered by whether the application starts and returns 200s. It requires a principled evaluation strategy that measures whether the AI pipeline produces accurate, honest, and useful outputs.

This document defines the evaluation philosophy, methodology, scope, and process across all AI components.

---

## Core Principle

> **Never assume the LLM produced a good answer. Measure it.**

Every AI component has a defined quality target. Every pipeline change is evaluated against the benchmark before it ships. Intuition about AI quality is not sufficient.

---

## Evaluation Scope

| Component                            | What Is Evaluated                                 |
| ------------------------------------ | ------------------------------------------------- |
| Resume Parsing                       | Extraction completeness and accuracy              |
| Skill Normalisation                  | Variant-to-canonical mapping accuracy             |
| Evidence Classification              | Correct evidence strength labelling               |
| Job Description Parsing              | Requirement extraction accuracy                   |
| Required vs Preferred Classification | Correct importance labelling                      |
| Matching Engine                      | Alignment accuracy per requirement                |
| Gap Analysis                         | Gap detection precision and recall                |
| Recommendations                      | Relevance, honesty, prioritisation quality        |
| End-to-End Pipeline                  | Full analysis output quality on benchmark dataset |

---

## Evaluation Methodology

### Level 1 — Unit Evaluation (Automated)

Each AI component is evaluated independently against a labelled test dataset.

**Input:** a test case (e.g. a resume fragment + expected extracted skills)
**Output:** component output
**Comparison:** output vs expected label
**Metric:** precision, recall, F1, accuracy (component-dependent)

These tests run in CI on every push. A failing metric below threshold blocks the merge.

---

### Level 2 — Integration Evaluation (Automated)

Full pipeline evaluation: a complete resume + job description pair → full analysis output compared against a human-labelled ground truth.

**Benchmark dataset:** 50–100 curated (resume, job, expected analysis) triples
**Frequency:** run on every significant pipeline change and weekly on main
**Output:** metric report comparing current pipeline vs previous baseline

---

### Level 3 — Human Evaluation (Periodic)

For components where automated metrics are insufficient (recommendation quality, explanation naturalness, honesty compliance), human reviewers evaluate samples.

**Frequency:** before any major release, and monthly in production
**Reviewers:** engineering team (initially), expanding to domain experts post-MVP
**Output:** qualitative scoring on defined rubrics

---

### Level 4 — Production Monitoring (Continuous)

Track signal quality metrics on live traffic without exposing user data.

- Parsing failure rate
- Schema validation rejection rate
- Average evidence strength distribution across analyses
- Recommendation acceptance rate (if user feedback implemented)

See [`../07-evaluation/ai-metrics.md`](./ai-metrics.md) for the full metric definitions.

---

## Evaluation Dataset Construction

### Sources

| Source                                  | Volume | Notes                                                 |
| --------------------------------------- | ------ | ----------------------------------------------------- |
| Synthetic resumes (hand-crafted)        | 20–30  | Covers edge cases, varied formats, adversarial inputs |
| Public sample resumes (with permission) | 20–30  | Real-world format diversity                           |
| Publicly available job descriptions     | 50–100 | Scraped from public job boards, no PII                |

All evaluation data is stored in `data/evaluation/` — never in production databases.

### Annotation Process

For each (resume, job description) pair:

1. Manual extraction of expected skills, evidence levels, and match classifications
2. Peer review by a second annotator
3. Disagreements resolved by consensus
4. Annotations stored as structured JSON alongside the input files

Annotation schema:

```json
{
  "dataset_id": "eval_001",
  "resume_file": "resumes/eval_001_resume.txt",
  "job_file": "jobs/eval_001_jd.txt",
  "expected_candidate_skills": [
    { "canonical_name": "Python", "evidence_strength": "explicit" },
    { "canonical_name": "PostgreSQL", "evidence_strength": "explicit" },
    { "canonical_name": "Docker", "evidence_strength": "none" }
  ],
  "expected_job_requirements": [
    { "canonical_name": "Python", "importance": "required" },
    { "canonical_name": "Docker", "importance": "required" },
    { "canonical_name": "Kubernetes", "importance": "preferred" }
  ],
  "expected_matches": [
    { "canonical_name": "Python", "alignment": "strong" },
    { "canonical_name": "Docker", "alignment": "missing" },
    { "canonical_name": "Kubernetes", "alignment": "missing" }
  ],
  "expected_gap_count": 2,
  "expected_high_priority_gaps": ["Docker"],
  "annotator": "eng_team",
  "annotation_date": "2026-01-15"
}
```

---

## Benchmark Versioning

The benchmark dataset is versioned in git alongside the codebase. Every evaluation run records:

- Dataset version
- Pipeline version (git commit hash)
- Taxonomy version
- LLM model version
- Metric results
- Timestamp

This creates a full audit trail of how pipeline changes affected quality over time.

---

## Evaluation Thresholds (MVP Targets)

| Component                         | Metric    | MVP Target       | Block-on-Fail |
| --------------------------------- | --------- | ---------------- | ------------- |
| Skill extraction                  | Precision | ≥ 0.85           | Yes           |
| Skill extraction                  | Recall    | ≥ 0.80           | Yes           |
| Evidence classification           | Accuracy  | ≥ 0.80           | Yes           |
| Required/preferred classification | Accuracy  | ≥ 0.85           | Yes           |
| Matching — strong alignment       | Precision | ≥ 0.80           | Yes           |
| Matching — missing alignment      | Recall    | ≥ 0.85           | Yes           |
| Gap detection                     | F1        | ≥ 0.78           | Yes           |
| JSON validity (LLM output)        | Rate      | 100% after retry | Yes           |
| Hallucination rate                | Rate      | < 2%             | Yes           |

"Block-on-fail" means the CI pipeline rejects the change if the metric falls below threshold.

---

## Evaluation as a Development Habit

Evaluation is not a one-time gate. It is built into the development workflow:

- Before any prompt change: run evaluation, record baseline
- After any prompt change: run evaluation, compare delta
- Before any model version change (e.g. gpt-4o-mini → gpt-4o): full benchmark comparison
- After taxonomy updates: re-run normalisation and matching evaluations
- Monthly: full benchmark run on production pipeline, compare to previous month

---

## Related Documents

- [`ai-metrics.md`](./ai-metrics.md) — full metric definitions and formulas
- [`matching-evaluation.md`](./matching-evaluation.md) — matching engine evaluation detail
- [`test-datasets.md`](./test-datasets.md) — benchmark dataset structure and contents
- [`../03-ai-intelligence/ai-system-overview.md`](../03-ai-intelligence/ai-system-overview.md) — AI component map
