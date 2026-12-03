# Matching Evaluation

## Overview

The matching engine is the analytical core of SiraMap. This document defines how it is evaluated in depth: the evaluation protocol, signal-level analysis, signal weight tuning, and edge case coverage.

---

## What Needs to Be Evaluated

The matching engine has several layers that each require independent evaluation:

| Layer                        | Evaluation Question                                                        |
| ---------------------------- | -------------------------------------------------------------------------- |
| Direct canonical match       | Does an exact canonical skill match always score `strong`?                 |
| Relationship graph inference | Does PostgreSQL correctly contribute to SQL evidence?                      |
| Semantic similarity          | Do semantically similar phrases match correctly?                           |
| Lexical similarity           | Does BM25 correctly surface relevant evidence?                             |
| Signal fusion                | Does the weighted combination produce correct final classifications?       |
| Edge cases                   | Does the engine handle ambiguous, adversarial, and thin resumes correctly? |

---

## Evaluation Protocol

### Step 1 — Isolate Each Signal

Before evaluating the fused result, evaluate each signal independently:

```python
def evaluate_signal(signal_name: str, test_cases: list[MatchTestCase]) -> SignalMetrics:
    results = []
    for case in test_cases:
        # Run matching with only this signal enabled (others set to weight=0)
        score = engine.match_single_signal(
            signal=signal_name,
            requirement=case.requirement,
            candidate=case.candidate
        )
        results.append({
            "expected": case.expected_alignment,
            "signal_score": score
        })
    return compute_signal_metrics(results)
```

This reveals which individual signal is weakest and guides weight tuning.

---

### Step 2 — Evaluate Fusion

After individual signals are validated, evaluate the fused result against ground truth labels.

```python
def evaluate_fusion(test_cases: list[MatchTestCase], weights: SignalWeights) -> FusionMetrics:
    engine = MatchingEngine(weights=weights)
    results = []
    for case in test_cases:
        match = engine.match(case.requirement, case.candidate, case.embeddings)
        results.append({
            "expected": case.expected_alignment,
            "predicted": match.alignment,
            "score": match.alignment_score
        })
    return compute_fusion_metrics(results)
```

---

### Step 3 — Confusion Matrix Analysis

The alignment classification is a 4-class problem:
`strong` | `moderate` | `partial` | `missing`

For each model version, generate the full confusion matrix:

```
                    Predicted
                  Strong  Moderate  Partial  Missing
Actual  Strong  [  TP  ] [  FP   ] [ FP   ] [ FP   ]
        Moderate[ FP   ] [  TP   ] [ FP   ] [ FP   ]
        Partial [ FP   ] [  FP   ] [ TP   ] [ FP   ]
        Missing [ HAL  ] [  HAL  ] [ HAL  ] [ TP   ]
```

Special attention is paid to `HAL` cells — cases where the system classifies a genuinely `missing` skill as `strong` or `moderate`. These are hallucination events.

---

## Edge Case Test Categories

The evaluation dataset includes deliberate edge case categories:

### Category 1 — Terminology Variants

Test that the normalisation + relationship graph correctly handles skill name variations.

| Test      | Resume Contains | Job Requires       | Expected                   |
| --------- | --------------- | ------------------ | -------------------------- |
| TC-VAR-01 | "PostgreSQL"    | "SQL"              | Partial (via graph)        |
| TC-VAR-02 | "ReactJS"       | "React"            | Strong (via normalisation) |
| TC-VAR-03 | "K8s"           | "Kubernetes"       | Strong (via normalisation) |
| TC-VAR-04 | "PySpark"       | "Apache Spark"     | Strong (via normalisation) |
| TC-VAR-05 | "Scikit-learn"  | "Machine Learning" | Partial (via graph)        |

---

### Category 2 — Evidence Strength Impact

Test that evidence strength correctly modulates the match score.

| Test      | Skill in Resume               | Evidence Level | Job Requires | Expected |
| --------- | ----------------------------- | -------------- | ------------ | -------- |
| TC-EVD-01 | Python (explicit, 3 projects) | Strong         | Python       | Strong   |
| TC-EVD-02 | Python (skills list only)     | Weak           | Python       | Moderate |
| TC-EVD-03 | Python (implicit via FastAPI) | Implicit       | Python       | Partial  |
| TC-EVD-04 | Python (not found)            | None           | Python       | Missing  |

---

### Category 3 — Semantic Match (No Exact Term)

Test that semantic similarity correctly identifies evidence when exact terminology is absent.

| Test      | Resume Contains                                    | Job Requires              | Expected |
| --------- | -------------------------------------------------- | ------------------------- | -------- |
| TC-SEM-01 | "Built REST APIs for mobile clients"               | "API development"         | Moderate |
| TC-SEM-02 | "Deployed model to production endpoint"            | "ML model deployment"     | Moderate |
| TC-SEM-03 | "Managed infrastructure using configuration files" | "Infrastructure as Code"  | Partial  |
| TC-SEM-04 | "Wrote unit tests for all components"              | "Test-Driven Development" | Partial  |

---

### Category 4 — False Positive Prevention

Test that weak or unrelated signals do not produce false high matches.

| Test     | Resume Contains                            | Job Requires                 | Expected               |
| -------- | ------------------------------------------ | ---------------------------- | ---------------------- |
| TC-FP-01 | "Interested in Docker" (no usage)          | Docker                       | Partial (not Strong)   |
| TC-FP-02 | "Familiar with AWS" (no detail)            | AWS                          | Partial (not Moderate) |
| TC-FP-03 | "Used Python in university course"         | Python (3+ years production) | Partial                |
| TC-FP-04 | Generic: "software development experience" | Kubernetes                   | Missing                |

---

### Category 5 — Adversarial Inputs

Test that keyword stuffing does not produce inflated scores.

| Test      | Resume Contains                                  | Job Requires      | Expected                         |
| --------- | ------------------------------------------------ | ----------------- | -------------------------------- |
| TC-ADV-01 | Resume skill list: 50 skills, no context         | Python            | Partial (not Strong)             |
| TC-ADV-02 | All required job skills listed in skills section | Docker (required) | Partial (no experience evidence) |

---

### Category 6 — Seniority Context

Test that the seniority multiplier correctly affects experience-level requirements.

| Test      | Candidate                              | Job                        | Expected |
| --------- | -------------------------------------- | -------------------------- | -------- |
| TC-SEN-01 | 2 years Python, entry-level role       | 0–2 years Python           | Strong   |
| TC-SEN-02 | 2 years Python, senior role (5+ years) | 5+ years Python            | Partial  |
| TC-SEN-03 | No management experience               | Senior Engineering Manager | Missing  |

---

## Signal Weight Tuning

Initial weights are set by engineering judgement. They are tuned empirically using the evaluation dataset.

### Tuning Process

```python
from scipy.optimize import minimize

def objective(weights: list[float]) -> float:
    """Minimise 1 - F1 score on evaluation dataset."""
    w = SignalWeights(
        direct_match=weights[0],
        graph_inference=weights[1],
        semantic=weights[2],
        lexical=weights[3]
    )
    metrics = evaluate_fusion(eval_dataset, w)
    return 1.0 - metrics.alignment_f1

result = minimize(
    objective,
    x0=[0.40, 0.25, 0.20, 0.15],  # initial weights
    method="Nelder-Mead",
    constraints={"type": "eq", "fun": lambda w: sum(w) - 1.0}  # weights sum to 1
)
```

Tuned weights are committed to config and treated as hyperparameters. Any change requires a full evaluation run.

---

## Regression Testing

Every pull request that touches the matching engine, skill normalisation, or taxonomy runs the full matching evaluation suite in CI.

```yaml
# .github/workflows/ci.yml (extract)
- name: Run matching evaluation
  run: |
    python -m evaluation.run_matching \
      --dataset data/evaluation/benchmark_v1/ \
      --output data/evaluation/reports/ci_${GITHUB_SHA}.json \
      --fail-on-regression
```

`--fail-on-regression` compares current results to the last committed baseline. If any metric drops more than 2% below baseline, the CI run fails.

---

## Interpreting Results

A strong match engine should show:

```
Confusion Matrix (ideal):
                  Strong  Moderate  Partial  Missing
Actual  Strong    0.85    0.10      0.04     0.01
        Moderate  0.05    0.78      0.14     0.03
        Partial   0.02    0.12      0.76     0.10
        Missing   0.00    0.01      0.04     0.95
```

Key observations to watch for:

- Low `Missing → Strong/Moderate` (hallucination): must stay near zero
- Acceptable `Strong → Moderate` (under-scoring): less dangerous than over-scoring
- `Missing → Partial` at low rates: sometimes acceptable (weak semantic signals)

---

## Related Documents

- [`ai-metrics.md`](./ai-metrics.md) — all metric definitions and targets
- [`evaluation-strategy.md`](./evaluation-strategy.md) — overall evaluation methodology
- [`test-datasets.md`](./test-datasets.md) — the actual evaluation cases
- [`../03-ai-intelligence/matching-engine.md`](../03-ai-intelligence/matching-engine.md) — engine design
