# Gap Analysis

## Purpose

Gap Analysis takes the alignment map produced by the Matching Engine and transforms it into a structured, prioritised, and explainable set of gaps — the specific requirements where the candidate's evidence is missing, weak, or insufficient.

This is the component that turns a score into a diagnosis.

---

## Input

The alignment map from the Matching Engine:

```
Per requirement:
  - requirement name (canonical)
  - importance (required / preferred)
  - alignment classification (Strong / Moderate / Partial / Missing)
  - alignment score
  - evidence source (section, text excerpt)
  - signals breakdown
```

---

## Gap Classification

Not all gaps are equal. The gap analysis engine classifies each gap on two dimensions:

### Dimension 1 — Severity

| Severity      | Condition                                                                        |
| ------------- | -------------------------------------------------------------------------------- |
| `critical`    | Required skill, alignment = Missing                                              |
| `significant` | Required skill, alignment = Partial                                              |
| `moderate`    | Preferred skill, alignment = Missing                                             |
| `minor`       | Preferred skill, alignment = Partial, or weak evidence on low-weight requirement |

### Dimension 2 — Type

| Type                | Meaning                                                                      |
| ------------------- | ---------------------------------------------------------------------------- |
| `absent`            | No evidence found anywhere in the resume                                     |
| `under_represented` | Evidence exists but is described vaguely or incompletely                     |
| `implicit_only`     | Evidence is inferred from related skills but not explicitly demonstrated     |
| `experience_gap`    | Skill is present but at insufficient depth/duration for the role's seniority |

---

## Gap Prioritisation

Gaps are sorted into a final prioritised list using the following scoring formula:

```
gap_priority_score =
    severity_weight
    × importance_weight
    × (1 - alignment_score)
    × seniority_multiplier

Where:
  severity_weight:
    critical    = 1.0
    significant = 0.75
    moderate    = 0.5
    minor       = 0.25

  importance_weight:
    required    = 1.0
    preferred   = 0.5

  seniority_multiplier:
    senior/staff/principal = 1.2
    mid = 1.0
    entry/junior = 0.8
```

Final grouping:

| Priority Band | Score Range |
| ------------- | ----------- |
| HIGH          | ≥ 0.7       |
| MEDIUM        | 0.35 – 0.69 |
| LOW           | < 0.35      |

---

## Gap Explanation Generation

Each gap needs a human-readable explanation. This is one of the two places where an LLM is used in the pipeline.

### Inputs to the LLM

```
System context:
  You are a career analyst explaining a specific skill gap to a candidate.
  Be specific, honest, and constructive. Do not suggest fabricating skills.
  Ground your explanation only in the following structured data.

Structured data (not raw resume text):
  - Requirement: Docker (required)
  - Job context: "Experience with Docker for containerising ML applications"
  - Candidate evidence: none found
  - Gap type: absent
  - Gap severity: critical
```

### Output Constraints

- Maximum 3 sentences
- Must reference the job requirement context
- Must reference the evidence state (absent / under-represented / implicit only)
- Must not suggest the candidate adds a skill they do not have

### Output Example

```
Docker is explicitly required for containerising ML applications in this role.
No evidence of Docker was found in your experience, projects, or skills section.
If you have used Docker but not documented it, add a project description that shows
it in context. If you genuinely have no experience with it, this is a real skill gap
to address before applying.
```

---

## Under-Representation Detection

A specific gap type that requires special handling: the candidate has the skill but has described it poorly.

Detection signals:

- Skill appears in skills list (weak evidence) but not in experience/projects (no explicit evidence)
- Related skill appears with strong evidence but the required skill itself is unnamed
- Experience bullets are very short or vague ("worked on backend systems")

When `gap_type = under_represented`, the recommendation changes fundamentally:

| Gap Type            | Recommendation                                                                                      |
| ------------------- | --------------------------------------------------------------------------------------------------- |
| `absent`            | "This is a genuine skill gap. Only add if you have real experience."                                |
| `under_represented` | "You likely have this experience — describe it specifically in your project or experience section." |

This distinction is the honesty constraint in action.

---

## Gap Analysis Output Structure

```json
{
  "analysis_id": "uuid",
  "total_requirements": 12,
  "matched_strong": 5,
  "matched_moderate": 3,
  "matched_partial": 2,
  "missing": 2,
  "gaps": [
    {
      "gap_id": "uuid",
      "canonical_name": "Docker",
      "importance": "required",
      "severity": "critical",
      "gap_type": "absent",
      "priority": "HIGH",
      "priority_score": 0.92,
      "alignment_score": 0.08,
      "job_context": "Experience with Docker for containerising ML applications",
      "evidence_found": null,
      "explanation": "Docker is explicitly required...",
      "recommendation_id": "uuid"
    }
  ],
  "alignment_summary": {
    "technical_skills": 0.78,
    "experience": 0.65,
    "projects": 0.82,
    "education": 1.0,
    "overall": 0.76
  }
}
```

---

## Alignment Summary Computation

The alignment summary shown on the dashboard is computed as a weighted average across requirement categories — not a single flat number.

| Category                    | Weights |
| --------------------------- | ------- |
| Technical Skills            | 0.40    |
| Experience (years + domain) | 0.30    |
| Project Evidence            | 0.20    |
| Education                   | 0.10    |

Each category score is the mean alignment score of all requirements in that category, weighted by requirement importance.

---

## Related Documents

- [`matching-engine.md`](./matching-engine.md) — produces the alignment map that gap analysis consumes
- [`recommendation-engine.md`](./recommendation-engine.md) — consumes gap analysis output
- [`../07-evaluation/matching-evaluation.md`](../07-evaluation/matching-evaluation.md) — how gap analysis accuracy is measured
