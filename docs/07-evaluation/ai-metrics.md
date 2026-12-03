# AI Metrics

## Overview

This document defines every measurable quality metric used to evaluate SiraMap's AI components. Each metric has a formula, a target threshold, and a clear definition of what it measures.

---

## Metric Taxonomy

Metrics are organised into four groups:

1. **Extraction metrics** — how accurately the pipeline extracts structured data from raw text
2. **Matching metrics** — how accurately the engine aligns candidate evidence to job requirements
3. **Recommendation metrics** — how useful and honest the recommendations are
4. **Operational metrics** — pipeline health, cost, and reliability

---

## Group 1 — Extraction Metrics

### 1.1 Skill Extraction Precision

**Definition:** Of all skills the system extracts, what fraction are correct (present in the ground truth)?

```
Precision = True Positives / (True Positives + False Positives)

True Positive:  system extracts skill X → skill X is in ground truth
False Positive: system extracts skill X → skill X is NOT in ground truth
                (hallucinated or incorrectly inferred)
```

**Target:** ≥ 0.85
**Interpretation:** A precision of 0.85 means 85% of extracted skills are correct. 15% are hallucinated or wrongly inferred.

---

### 1.2 Skill Extraction Recall

**Definition:** Of all skills in the ground truth, what fraction does the system extract?

```
Recall = True Positives / (True Positives + False Negatives)

False Negative: ground truth contains skill X → system fails to extract it
```

**Target:** ≥ 0.80
**Interpretation:** A recall of 0.80 means the system finds 80% of the skills that are genuinely present. 20% are missed.

---

### 1.3 Skill Extraction F1

**Definition:** Harmonic mean of precision and recall. The primary combined metric for extraction quality.

```
F1 = 2 × (Precision × Recall) / (Precision + Recall)
```

**Target:** ≥ 0.82

---

### 1.4 Evidence Strength Accuracy

**Definition:** Of all skills extracted, what fraction are labelled with the correct evidence strength (explicit / implicit / weak / none)?

```
Evidence Accuracy = Correctly labelled skills / Total extracted skills
```

**Target:** ≥ 0.80

**Granular breakdown (for analysis):**

| Ground Truth | Predicted    | Count | Label             |
| ------------ | ------------ | ----- | ----------------- |
| explicit     | explicit     | N     | Correct           |
| explicit     | implicit     | N     | Off-by-one        |
| explicit     | weak         | N     | Significant error |
| implicit     | explicit     | N     | False upgrade     |
| none         | any non-none | N     | Hallucination     |

Errors where the system upgrades `none` to any positive label are tracked separately as **evidence hallucination rate** (target: < 2%).

---

### 1.5 Job Requirement Extraction F1

**Definition:** F1 score for requirements extracted from job descriptions, evaluated the same way as skill extraction.

**Target:** ≥ 0.85

---

### 1.6 Required vs Preferred Classification Accuracy

**Definition:** Of all extracted requirements, what fraction are correctly classified as `required` or `preferred`?

```
Classification Accuracy = Correctly classified / Total requirements
```

**Target:** ≥ 0.85

**Note:** Misclassifying a `required` skill as `preferred` is a more serious error than the reverse (it causes a genuine gap to appear lower priority than it should). Track these separately:

- `required → preferred` (dangerous) — target: < 5%
- `preferred → required` (conservative) — target: < 15%

---

### 1.7 JSON Validity Rate

**Definition:** Fraction of LLM responses that produce valid JSON conforming to the schema, before retry logic.

```
JSON Validity Rate = Valid responses / Total responses (first attempt)
```

**Target:** ≥ 0.90 on first attempt
**With retry (up to 2):** ≥ 0.99

Responses failing validation after all retries are pipeline failures — tracked as **extraction failure rate** (target: < 1%).

---

## Group 2 — Matching Metrics

### 2.1 Alignment Classification Accuracy

**Definition:** Of all (requirement, candidate) pairs evaluated, what fraction are classified with the correct alignment level (strong / moderate / partial / missing)?

```
Alignment Accuracy = Correctly classified pairs / Total pairs
```

**Target:** ≥ 0.78

---

### 2.2 Missing Detection Recall

**Definition:** Of all requirements that are genuinely missing from the candidate profile (ground truth = missing), what fraction does the system correctly identify as missing?

This is the most safety-critical metric: failing to detect a missing skill means the candidate is not informed of a genuine gap.

```
Missing Recall = Correctly identified missing / Total ground-truth missing
```

**Target:** ≥ 0.85

---

### 2.3 Strong Match Precision

**Definition:** Of all requirements the system classifies as `strong`, what fraction are genuinely strong matches in the ground truth?

A false `strong` rating misleads the candidate into thinking they are well-qualified when they are not.

```
Strong Precision = Correctly classified strong / All classified as strong
```

**Target:** ≥ 0.80

---

### 2.4 Relationship Graph Coverage

**Definition:** For requirements that are only matchable via the skill relationship graph (e.g. SQL matched via PostgreSQL), what fraction does the system correctly match at `partial` or higher?

```
Graph Coverage = Graph-mediated correct matches / Total graph-mediated opportunities
```

**Target:** ≥ 0.75

This metric validates whether the skill relationship graph is actually adding value.

---

### 2.5 Hallucination Rate

**Definition:** Fraction of `strong` or `moderate` match classifications where no evidence actually exists in the candidate profile (ground truth = `missing`).

```
Hallucination Rate = False strong/moderate classifications / Total missing (ground truth)
```

**Target:** < 2%

This is a hard safety threshold. If hallucination rate exceeds 2%, the pipeline must not ship.

---

## Group 3 — Recommendation Metrics

Recommendation quality is harder to measure automatically. It requires a combination of automated checks and periodic human evaluation.

### 3.1 Priority Alignment Score

**Definition:** Pearson correlation between system-assigned priority scores and human-assigned priority scores on the benchmark evaluation set.

**Target:** ≥ 0.80

---

### 3.2 Honesty Compliance Rate

**Definition:** Fraction of recommendations for `absent` gaps that include the required honesty note ("only add this if you genuinely have this experience").

```
Honesty Rate = Recommendations with honesty note / Total absent-gap recommendations
```

**Target:** 100% (this is enforced by code, not AI)

---

### 3.3 Recommendation Relevance (Human Evaluation)

**Definition:** Human evaluators rate each recommendation on a 1–5 scale for relevance to the specific gap.

| Score | Meaning                                                       |
| ----- | ------------------------------------------------------------- |
| 5     | Directly addresses the gap with specific, actionable guidance |
| 4     | Relevant, mildly generic                                      |
| 3     | Partially relevant                                            |
| 2     | Tangentially relevant                                         |
| 1     | Irrelevant or misleading                                      |

**Target:** Mean score ≥ 4.0

---

### 3.4 No-Fabrication Rate (Human Evaluation)

**Definition:** Human evaluators flag any recommendation that suggests adding skills not evidenced in the resume.

**Target:** 0 fabrication instances per evaluation cycle

---

## Group 4 — Operational Metrics

These are tracked in production, not on the benchmark dataset.

### 4.1 Pipeline Success Rate

```
Success Rate = Completed analyses / Total submitted analyses
```

**Target:** ≥ 99%

---

### 4.2 LLM Token Usage per Analysis

Track average total tokens used per complete analysis (resume extraction + JD extraction + all explanation calls).

**Target:** ≤ 10,000 tokens average per analysis (across all calls)
**Alert threshold:** > 20,000 tokens (indicates runaway prompt or unexpected input)

---

### 4.3 Estimated Cost per Analysis

Computed from token usage × model pricing.

**Target:** ≤ $0.02 per analysis at MVP scale
**Reviewed:** monthly; used to inform model selection decisions

---

### 4.4 Parsing Failure Rate

```
Parsing Failure Rate = Failed parse jobs / Total submitted files
```

**Target:** < 1%

---

### 4.5 P90 Analysis Latency

End-to-end time from analysis submission to `complete` status.

**Target:** < 60 seconds (P90)
**Alert threshold:** > 120 seconds

---

## Metric Reporting

Every evaluation run produces a structured report:

```json
{
  "run_id": "eval_run_20260115_001",
  "pipeline_version": "git:abc1234",
  "dataset_version": "v1.2",
  "taxonomy_version": "v2.1",
  "llm_model": "gpt-4o-mini-2024-07-18",
  "timestamp": "2026-01-15T14:32:00Z",
  "metrics": {
    "skill_extraction_precision": 0.87,
    "skill_extraction_recall": 0.83,
    "skill_extraction_f1": 0.85,
    "evidence_accuracy": 0.82,
    "hallucination_rate": 0.008,
    "alignment_accuracy": 0.81,
    "missing_detection_recall": 0.88,
    "strong_match_precision": 0.84,
    "json_validity_rate_first_attempt": 0.94
  },
  "thresholds_passed": true,
  "regressions": []
}
```

Reports are stored in `data/evaluation/reports/` and committed to git for trend tracking.

---

## Related Documents

- [`evaluation-strategy.md`](./evaluation-strategy.md) — overall evaluation methodology
- [`matching-evaluation.md`](./matching-evaluation.md) — detailed matching engine evaluation
- [`test-datasets.md`](./test-datasets.md) — benchmark dataset structure
