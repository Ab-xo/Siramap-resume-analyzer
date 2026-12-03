# Job Schema

## Overview

This document defines the full JSON schema for the **Job Requirement Profile** — the structured output produced by the Job Intelligence pipeline from a raw job description.

This schema is enforced via Pydantic on the backend. LLM output is validated against it before any downstream processing.

---

## Top-Level Schema

```json
{
  "schema_version": "1.0",
  "job_profile_id": "uuid",
  "parsed_at": "ISO 8601 datetime",
  "parse_confidence": 0.92,
  "role": { ... },
  "required_skills": [ ... ],
  "preferred_skills": [ ... ],
  "experience_requirements": { ... },
  "education_requirements": { ... },
  "responsibilities": [ ... ],
  "domain_knowledge": [ ... ],
  "derived": { ... }
}
```

---

## `role`

Core identity of the position.

```json
{
  "role": {
    "title": "Machine Learning Engineer",
    "seniority": "senior",
    "department": "AI Platform",
    "employment_type": "full_time",
    "remote_policy": "hybrid",
    "company": "string | null",
    "location": "string | null"
  }
}
```

`seniority` values: `entry` | `junior` | `mid` | `senior` | `staff` | `principal` | `lead` | `manager` | `unknown`

`employment_type` values: `full_time` | `part_time` | `contract` | `internship` | `unknown`

`remote_policy` values: `remote` | `hybrid` | `onsite` | `unknown`

---

## `required_skills`

Skills explicitly or confidently classified as required for the role.

```json
{
  "required_skills": [
    {
      "canonical_name": "Python",
      "raw_name": "Python",
      "category": "language",
      "importance": "required",
      "classification_confidence": 0.97,
      "context": "Strong proficiency in Python is required for this role.",
      "years_required": null
    },
    {
      "canonical_name": "Docker",
      "raw_name": "Docker",
      "category": "devops",
      "importance": "required",
      "classification_confidence": 0.91,
      "context": "Experience containerising applications with Docker.",
      "years_required": null
    }
  ]
}
```

Notes:

- `context` is the original sentence from the JD that mentions this skill — used in gap explanations
- `classification_confidence` is the model's confidence that this skill is truly `required` (not `preferred`)
- `years_required` is populated when the JD specifies (e.g. "3+ years of Python")

---

## `preferred_skills`

Skills classified as nice-to-have, bonus, or preferred.

```json
{
  "preferred_skills": [
    {
      "canonical_name": "Kubernetes",
      "raw_name": "Kubernetes / K8s",
      "category": "devops",
      "importance": "preferred",
      "classification_confidence": 0.88,
      "context": "Experience with Kubernetes is a plus.",
      "years_required": null
    }
  ]
}
```

---

## `experience_requirements`

```json
{
  "experience_requirements": {
    "min_years_total": 5,
    "min_years_domain": 3,
    "domain": "machine learning",
    "notes": "Experience deploying ML models to production is strongly preferred.",
    "management_experience_required": false,
    "ic_or_management": "ic"
  }
}
```

`ic_or_management` values: `ic` (individual contributor) | `management` | `both` | `unknown`

---

## `education_requirements`

```json
{
  "education_requirements": {
    "degree_required": false,
    "required_level": null,
    "preferred_level": "bachelors",
    "fields_of_study": ["Computer Science", "Statistics", "Mathematics"],
    "notes": "Equivalent practical experience considered in lieu of degree."
  }
}
```

`required_level` / `preferred_level` values: `high_school` | `associates` | `bachelors` | `masters` | `phd` | `null`

---

## `responsibilities`

Key activities and deliverables expected in the role.

```json
{
  "responsibilities": [
    "Design and implement ML pipelines for production use",
    "Collaborate with product and data teams to define model requirements",
    "Monitor model performance and manage retraining pipelines",
    "Mentor junior engineers on ML best practices"
  ]
}
```

---

## `domain_knowledge`

Domain-specific knowledge requirements that are distinct from technical skills.

```json
{
  "domain_knowledge": [
    {
      "area": "Natural Language Processing",
      "importance": "required",
      "context": "Experience building NLP systems for classification and extraction tasks."
    },
    {
      "area": "Model evaluation and benchmarking",
      "importance": "preferred",
      "context": "Familiarity with offline evaluation frameworks is a plus."
    }
  ]
}
```

---

## `derived`

Computed fields generated after extraction.

```json
{
  "derived": {
    "total_required_skills": 8,
    "total_preferred_skills": 4,
    "primary_skill_category": "ml_framework",
    "seniority_confidence": 0.94,
    "requires_management": false,
    "requires_deployment_experience": true,
    "technical_depth": "high",
    "jd_completeness_score": 0.85
  }
}
```

`technical_depth` values: `low` | `medium` | `high`

`jd_completeness_score`: 0.0–1.0 estimate of how detailed and structured the source JD was. Low scores indicate ambiguous extraction.

---

## Schema Versioning

Same versioning strategy as the resume schema:

- `schema_version` field at top level
- Additive changes: minor version bump
- Breaking changes: major version bump with reprocessing required

---

## Pydantic Model (Backend Reference)

```python
class SkillRequirement(BaseModel):
    canonical_name: str
    raw_name: str
    category: str
    importance: Literal["required", "preferred"]
    classification_confidence: float
    context: str | None = None
    years_required: int | None = None

class ExperienceRequirements(BaseModel):
    min_years_total: int | None = None
    min_years_domain: int | None = None
    domain: str | None = None
    notes: str | None = None
    management_experience_required: bool = False
    ic_or_management: str = "unknown"

class JobProfile(BaseModel):
    schema_version: str = "1.0"
    job_profile_id: str
    parsed_at: datetime
    parse_confidence: float
    role: RoleInfo
    required_skills: list[SkillRequirement]
    preferred_skills: list[SkillRequirement]
    experience_requirements: ExperienceRequirements
    education_requirements: EducationRequirements
    responsibilities: list[str]
    domain_knowledge: list[DomainKnowledge]
    derived: JobDerivedFields
```

---

## Related Documents

- [`data-model.md`](./data-model.md) — `job_profiles` table that stores this schema
- [`../03-ai-intelligence/job-intelligence.md`](../03-ai-intelligence/job-intelligence.md) — pipeline that produces this schema
- [`../03-ai-intelligence/matching-engine.md`](../03-ai-intelligence/matching-engine.md) — consumes this schema for matching
