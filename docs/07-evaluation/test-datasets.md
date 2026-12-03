# Test Datasets

## Overview

This document describes the structure, contents, construction process, and governance of the evaluation datasets used to measure SiraMap's AI pipeline quality.

All evaluation data lives in `data/evaluation/` and is versioned in git. It is never mixed with production data.

---

## Dataset Directory Structure

```
data/evaluation/
├── benchmark/
│   ├── v1/
│   │   ├── index.json                    # Dataset manifest
│   │   ├── resumes/
│   │   │   ├── eval_001_resume.txt
│   │   │   ├── eval_002_resume.txt
│   │   │   └── ...
│   │   ├── jobs/
│   │   │   ├── eval_001_jd.txt
│   │   │   ├── eval_002_jd.txt
│   │   │   └── ...
│   │   └── labels/
│   │       ├── eval_001_labels.json
│   │       ├── eval_002_labels.json
│   │       └── ...
│   └── v2/                               # Future version
│
├── unit/
│   ├── skill_normalisation/
│   │   └── normalisation_cases.json
│   ├── evidence_classification/
│   │   └── evidence_cases.json
│   └── matching/
│       └── matching_cases.json
│
├── reports/
│   ├── eval_run_20260115_001.json
│   └── ...
│
└── README.md                             # Dataset documentation
```

---

## Benchmark Dataset (v1)

### Target Size

| Type                                          | Count |
| --------------------------------------------- | ----- |
| Resume + JD pairs (annotated)                 | 60    |
| Resume-only cases (for extraction evaluation) | 20    |
| JD-only cases (for JD parsing evaluation)     | 20    |

### Coverage Requirements

The benchmark must cover the following dimensions:

#### Resume Types

| Type                                   | Count |
| -------------------------------------- | ----- |
| Software engineer (generalist)         | 10    |
| Machine learning / data scientist      | 10    |
| Backend engineer (Python)              | 10    |
| Frontend / full-stack engineer         | 8     |
| DevOps / platform engineer             | 8     |
| Data engineer                          | 7     |
| Early career / student (sparse resume) | 7     |

#### Resume Formats

| Format                                   | Count |
| ---------------------------------------- | ----- |
| Well-structured with clear sections      | 25    |
| Missing section headers                  | 10    |
| Densely written prose (no bullet points) | 8     |
| Keyword-stuffed skills section           | 7     |
| Very short (< 300 words)                 | 5     |
| Very long (> 1500 words)                 | 5     |

#### Job Description Types

| Type                                                | Count |
| --------------------------------------------------- | ----- |
| Well-structured with clear required/preferred split | 25    |
| Flat list (no required/preferred distinction)       | 15    |
| Very detailed (20+ requirements)                    | 10    |
| Minimal / vague (< 5 explicit requirements)         | 10    |

---

## Label Schema

Each evaluation case has a corresponding label file:

```json
{
  "case_id": "eval_001",
  "resume_file": "resumes/eval_001_resume.txt",
  "job_file": "jobs/eval_001_jd.txt",
  "annotator": "eng_lead",
  "review_annotator": "eng_team_2",
  "annotation_date": "2026-01-15",
  "annotation_confidence": "high",

  "expected_candidate_profile": {
    "career_level": "mid",
    "total_years_experience": 3.5,
    "skills": [
      {
        "canonical_name": "Python",
        "evidence_strength": "explicit",
        "note": "Appears in 3 experience bullets and all projects"
      },
      {
        "canonical_name": "PostgreSQL",
        "evidence_strength": "explicit",
        "note": "Listed in skills and mentioned in 2 projects"
      },
      {
        "canonical_name": "Docker",
        "evidence_strength": "none",
        "note": "Not present anywhere in resume"
      },
      {
        "canonical_name": "SQL",
        "evidence_strength": "implicit",
        "note": "Implied by PostgreSQL — not named directly"
      }
    ]
  },

  "expected_job_profile": {
    "seniority": "mid",
    "required_skills": [
      { "canonical_name": "Python", "importance": "required" },
      { "canonical_name": "SQL", "importance": "required" },
      { "canonical_name": "Docker", "importance": "required" }
    ],
    "preferred_skills": [
      { "canonical_name": "Kubernetes", "importance": "preferred" }
    ]
  },

  "expected_matches": [
    {
      "canonical_name": "Python",
      "alignment": "strong",
      "note": "Strong explicit evidence across experience and projects"
    },
    {
      "canonical_name": "SQL",
      "alignment": "partial",
      "note": "Only via PostgreSQL graph inference — not named directly"
    },
    {
      "canonical_name": "Docker",
      "alignment": "missing",
      "note": "No evidence anywhere"
    },
    {
      "canonical_name": "Kubernetes",
      "alignment": "missing",
      "note": "No evidence anywhere"
    }
  ],

  "expected_gaps": [
    {
      "canonical_name": "Docker",
      "severity": "critical",
      "gap_type": "absent",
      "priority": "HIGH"
    },
    {
      "canonical_name": "SQL",
      "severity": "significant",
      "gap_type": "implicit_only",
      "priority": "MEDIUM"
    }
  ],

  "expected_high_priority_gap_names": ["Docker"],
  "expected_gap_count": 2
}
```

---

## Unit Test Cases

### Skill Normalisation Cases

```json
[
  {
    "case_id": "norm_001",
    "input": "ReactJS",
    "expected_canonical": "React",
    "category": "variant_mapping"
  },
  {
    "case_id": "norm_002",
    "input": "PostgreSQL Database",
    "expected_canonical": "PostgreSQL",
    "category": "suffix_removal"
  },
  {
    "case_id": "norm_003",
    "input": "K8s",
    "expected_canonical": "Kubernetes",
    "category": "abbreviation"
  },
  {
    "case_id": "norm_004",
    "input": "ML",
    "expected_canonical": "Machine Learning",
    "category": "abbreviation"
  },
  {
    "case_id": "norm_005",
    "input": "TensorFlow 2.0",
    "expected_canonical": "TensorFlow",
    "category": "version_stripping"
  },
  {
    "case_id": "norm_006",
    "input": "react native",
    "expected_canonical": "React Native",
    "category": "case_normalisation",
    "note": "React Native is distinct from React"
  }
]
```

---

### Evidence Classification Cases

```json
[
  {
    "case_id": "evd_001",
    "skill": "Python",
    "context_sentence": "Built ML classification pipeline using Python and Scikit-learn, achieving 94% accuracy.",
    "expected_evidence": "explicit",
    "section": "experience"
  },
  {
    "case_id": "evd_002",
    "skill": "Python",
    "context_sentence": "Python",
    "expected_evidence": "weak",
    "section": "skills",
    "note": "Skills list entry only — no supporting context"
  },
  {
    "case_id": "evd_003",
    "skill": "REST APIs",
    "context_sentence": "Developed FastAPI backend serving 10,000 daily requests.",
    "expected_evidence": "implicit",
    "section": "experience",
    "note": "REST implied by FastAPI, not named directly"
  },
  {
    "case_id": "evd_004",
    "skill": "Docker",
    "context_sentence": "Interested in containerisation and cloud-native technologies.",
    "expected_evidence": "weak",
    "section": "summary",
    "note": "Interest stated but no demonstrated usage"
  }
]
```

---

## Data Sources and Provenance

| Source Type                        | Usage                        | Privacy Controls                     |
| ---------------------------------- | ---------------------------- | ------------------------------------ |
| Hand-crafted synthetic resumes     | Primary — edge case coverage | No real PII; all names are fictional |
| Public resume samples (anonymised) | Diversity of formats         | PII stripped before inclusion        |
| Public job descriptions            | JD parsing evaluation        | No PII involved                      |

**All evaluation data is synthetic or anonymised.** No real user data from production is ever used in evaluation datasets.

---

## Dataset Versioning

Datasets are versioned using semantic versioning:

- **Minor version** (v1.0 → v1.1): new cases added, no changes to existing labels
- **Major version** (v1.x → v2.0): labels corrected or schema changed — requires full re-run of all historical metrics

The dataset version is recorded in every evaluation run report. This allows accurate comparison of model/pipeline performance across time, even as the dataset evolves.

---

## Dataset Growth Plan

| Phase                  | Target Cases | Focus                                       |
| ---------------------- | ------------ | ------------------------------------------- |
| Phase 7 (initial)      | 60 pairs     | Core coverage across role types and formats |
| Post-launch (3 months) | 150 pairs    | User-observed failure modes                 |
| Post-launch (6 months) | 300 pairs    | Edge cases, adversarial inputs              |

As the user base grows, carefully anonymised production failure cases (where the system produced a clearly wrong result) are the highest-value additions to the evaluation set.

---

## Related Documents

- [`evaluation-strategy.md`](./evaluation-strategy.md) — overall methodology
- [`ai-metrics.md`](./ai-metrics.md) — metric definitions and thresholds
- [`matching-evaluation.md`](./matching-evaluation.md) — matching-specific test cases and analysis
