# Matching Engine

## Purpose

The Matching Engine takes a Candidate Profile and a Job Requirement Profile and produces a structured alignment map: for each job requirement, how well does the candidate's evidence support it?

This is the analytical core of SiraMap. It is designed to be measurable, replaceable, and free of hallucination.

---

## Design Principle

The matching engine is deterministic and rule-governed. It does not use an LLM to make match/no-match decisions. LLMs are used upstream (extraction) and downstream (explanation generation) — not inside the scoring logic itself.

This means:

- Match scores are reproducible
- Scores can be unit tested with fixtures
- The matching logic can be benchmarked against a labelled dataset
- No risk of LLM hallucinating a match

---

## Inputs

```
Candidate Profile
  ├── Skills (canonical names, evidence strength, evidence sources)
  ├── Experience (companies, roles, responsibilities, technologies)
  ├── Projects (names, descriptions, technologies)
  ├── Education
  └── Certifications

Job Requirement Profile
  ├── Required Skills (canonical names, context sentences)
  ├── Preferred Skills
  ├── Experience Requirements (years, domain)
  ├── Education Requirements
  └── Responsibilities
```

---

## Matching Pipeline

```
For each requirement R in the Job Profile:
        ↓
1. Direct Skill Lookup
   Search candidate skills for exact canonical match
        ↓
2. Relationship Graph Traversal
   If no direct match, traverse skill graph for implies/related edges
   (e.g. PostgreSQL → SQL, FastAPI → REST APIs)
        ↓
3. Lexical Similarity
   BM25 / TF-IDF: compare R's context sentence against
   all experience and project text
        ↓
4. Semantic Similarity
   Embed R's context sentence
   Compute cosine similarity against candidate's pre-computed embeddings
   (skills, experience bullets, project descriptions)
        ↓
5. Evidence Strength Multiplier
   Apply evidence strength weight to all candidate signals:
     explicit   → ×1.0
     implicit   → ×0.7
     weak       → ×0.3
        ↓
6. Signal Fusion
   Weighted combination of all signals into alignment_score (0.0–1.0)
        ↓
7. Classification
   Map alignment_score to category:
     0.75–1.0  → Strong
     0.50–0.74 → Moderate
     0.25–0.49 → Partial
     0.00–0.24 → Missing
        ↓
8. Evidence Source Attribution
   Record which resume section and text excerpt contributed
   the highest-scoring signal
```

---

## Signal Weights (Default Configuration)

| Signal                           | Default Weight |
| -------------------------------- | -------------- |
| Direct canonical skill match     | 0.40           |
| Relationship graph inference     | 0.25           |
| Semantic similarity (embeddings) | 0.20           |
| Lexical similarity (BM25)        | 0.15           |

Weights are configurable and should be tuned against the evaluation benchmark dataset. See [`../07-evaluation/matching-evaluation.md`](../07-evaluation/matching-evaluation.md).

---

## Alignment Score → Classification

```
alignment_score = Σ(signal_i × weight_i × evidence_strength_multiplier)

Classification:
  ≥ 0.75  →  Strong     (evidence clearly supports requirement)
  ≥ 0.50  →  Moderate   (reasonable evidence, some gaps)
  ≥ 0.25  →  Partial    (weak or indirect evidence only)
  < 0.25  →  Missing    (no meaningful evidence found)
```

---

## Match Result Structure

```json
{
  "requirement_id": "uuid",
  "canonical_name": "Docker",
  "importance": "required",
  "alignment": "missing",
  "alignment_score": 0.08,
  "evidence_source": null,
  "signals": {
    "direct_match": 0.0,
    "graph_inference": 0.0,
    "semantic": 0.12,
    "lexical": 0.05
  },
  "explanation_hint": "No Docker evidence found. Closest signal: 'deployed application' in project section (low confidence)."
}
```

---

## Handling Seniority

The job profile carries a `seniority` field. The matching engine applies seniority context in two ways:

1. **Experience requirement matching** — a candidate with 2 years of experience applying for a senior role (typically requiring 5+) will receive a `Partial` on the experience requirement regardless of other signals

2. **Responsibility complexity** — senior roles expect evidence of ownership, system design, and leadership. The semantic matching includes responsibility-level signals for these dimensions

---

## Handling Preferred vs Required Requirements

| Requirement Type | Gap Weight in Gap Analysis | Recommendation Priority |
| ---------------- | -------------------------- | ----------------------- |
| `required`       | Full weight                | HIGH or MEDIUM          |
| `preferred`      | Reduced weight             | MEDIUM or LOW           |

A `Missing` classification on a `required` skill is always HIGH priority. A `Missing` on a `preferred` skill is at most MEDIUM.

---

## Embedding Strategy

Pre-computation approach:

- Resume experience and project text is embedded at parse time and stored in `pgvector`
- Embeddings are reused across multiple job analyses for the same resume version
- Job requirement embeddings are computed at analysis time (job descriptions are less stable)

This avoids re-embedding the same resume content for every new job analysis.

---

## Performance Targets

| Operation                                                 | Target         |
| --------------------------------------------------------- | -------------- |
| Direct + graph lookup per requirement                     | < 5 ms         |
| Lexical scoring per requirement                           | < 10 ms        |
| Semantic scoring per requirement (with cached embeddings) | < 20 ms        |
| Full match for 20-requirement job                         | < 500 ms total |

---

## Related Documents

- [`skill-intelligence.md`](./skill-intelligence.md) — normalisation and graph feeding into matching
- [`gap-analysis.md`](./gap-analysis.md) — what happens with match results
- [`../07-evaluation/matching-evaluation.md`](../07-evaluation/matching-evaluation.md) — how matching accuracy is measured
