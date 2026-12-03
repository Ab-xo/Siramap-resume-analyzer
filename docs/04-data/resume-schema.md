# Resume Schema

## Overview

This document defines the full JSON schema for the **Candidate Profile** — the structured output produced by the Resume Intelligence pipeline from a raw resume document.

This schema is enforced via Pydantic on the backend. Any LLM output that does not conform is rejected and retried.

---

## Top-Level Schema

```json
{
  "schema_version": "1.0",
  "resume_version_id": "uuid",
  "parsed_at": "ISO 8601 datetime",
  "parse_confidence": 0.95,
  "identity": { ... },
  "education": [ ... ],
  "experience": [ ... ],
  "projects": [ ... ],
  "skills": [ ... ],
  "certifications": [ ... ],
  "achievements": [ ... ],
  "derived": { ... }
}
```

---

## `identity`

Personal and contact information extracted from the resume.

```json
{
  "identity": {
    "name": "string | null",
    "email": "string | null",
    "phone": "string | null",
    "location": "string | null",
    "linkedin_url": "string | null",
    "github_url": "string | null",
    "portfolio_url": "string | null",
    "summary": "string | null"
  }
}
```

Notes:

- All fields nullable — not all resumes contain all contact details
- PII fields (`name`, `email`, `phone`, `location`) are never included in LLM prompts for gap analysis or recommendations

---

## `education`

Array of education entries, most recent first.

```json
{
  "education": [
    {
      "institution": "string",
      "degree": "string | null",
      "field_of_study": "string | null",
      "start_date": "YYYY-MM | YYYY | null",
      "end_date": "YYYY-MM | YYYY | null",
      "is_current": false,
      "gpa": "float | null",
      "highlights": ["string"],
      "location": "string | null"
    }
  ]
}
```

---

## `experience`

Array of work experience entries, most recent first.

```json
{
  "experience": [
    {
      "company": "string",
      "role": "string",
      "start_date": "YYYY-MM | YYYY | null",
      "end_date": "YYYY-MM | YYYY | null",
      "is_current": false,
      "duration_months": "integer | null",
      "location": "string | null",
      "employment_type": "full_time | part_time | contract | internship | freelance | null",
      "responsibilities": ["string"],
      "technologies": ["string (canonical)"],
      "achievements": ["string"],
      "domain": "string | null"
    }
  ]
}
```

Notes:

- `technologies` contains canonical skill names after normalisation
- `duration_months` is computed if start and end dates are both available

---

## `projects`

Array of project entries.

```json
{
  "projects": [
    {
      "name": "string",
      "description": "string",
      "technologies": ["string (canonical)"],
      "start_date": "YYYY-MM | null",
      "end_date": "YYYY-MM | null",
      "url": "string | null",
      "repository_url": "string | null",
      "highlights": ["string"],
      "is_professional": false
    }
  ]
}
```

Notes:

- `is_professional` is true when the project is described in a work context vs a personal side project
- `highlights` contains extracted quantified outcomes ("Achieved 92% accuracy on test set")

---

## `skills`

Array of skill entries after normalisation and evidence classification.

```json
{
  "skills": [
    {
      "canonical_name": "Python",
      "raw_names": ["Python", "python3"],
      "category": "language",
      "evidence_strength": "explicit | implicit | weak | none",
      "evidence_sources": [
        {
          "section": "experience | projects | skills | education | certifications",
          "entity": "Company name or Project name",
          "excerpt": "Built ML pipeline using Python and Scikit-learn"
        }
      ],
      "first_seen_date": "YYYY | null",
      "years_of_evidence": "float | null"
    }
  ]
}
```

Notes:

- `evidence_strength` is the single most important field for the matching engine
- `evidence_sources` enables the dashboard to show the candidate exactly where a skill was found
- `years_of_evidence` is estimated from the dates of entries where the skill appears

---

## `certifications`

```json
{
  "certifications": [
    {
      "name": "string",
      "issuer": "string | null",
      "issue_date": "YYYY-MM | YYYY | null",
      "expiry_date": "YYYY-MM | YYYY | null",
      "credential_id": "string | null",
      "url": "string | null"
    }
  ]
}
```

---

## `achievements`

Standalone achievement entries not attached to a specific role or project.

```json
{
  "achievements": [
    {
      "description": "string",
      "date": "YYYY-MM | YYYY | null",
      "category": "award | publication | speaking | open_source | competition | other | null"
    }
  ]
}
```

---

## `derived`

Computed fields generated after extraction. Not produced by the LLM — calculated deterministically from the extracted data.

```json
{
  "derived": {
    "total_years_experience": 4.5,
    "career_level": "mid",
    "primary_domain": "machine_learning",
    "skill_count": 18,
    "skills_with_explicit_evidence": 12,
    "skills_with_implicit_evidence": 4,
    "skills_weak_only": 2,
    "has_quantified_achievements": true,
    "education_level": "bachelors | masters | phd | bootcamp | self_taught | unknown"
  }
}
```

---

## Schema Versioning

The schema is versioned via `schema_version` at the top level. When the schema changes:

- **Additive changes** (new nullable fields): increment minor version (1.0 → 1.1). Existing profiles remain valid.
- **Breaking changes** (removed fields, type changes): increment major version (1.0 → 2.0). Old profiles must be reprocessed or migrated.

The `schema_version` field allows the API to handle multiple profile versions simultaneously during migration windows.

---

## Pydantic Model (Backend Reference)

```python
class SkillEvidence(BaseModel):
    section: str
    entity: str
    excerpt: str

class Skill(BaseModel):
    canonical_name: str
    raw_names: list[str]
    category: str
    evidence_strength: Literal["explicit", "implicit", "weak", "none"]
    evidence_sources: list[SkillEvidence]
    first_seen_date: str | None = None
    years_of_evidence: float | None = None

class ExperienceEntry(BaseModel):
    company: str
    role: str
    start_date: str | None = None
    end_date: str | None = None
    is_current: bool = False
    duration_months: int | None = None
    location: str | None = None
    employment_type: str | None = None
    responsibilities: list[str]
    technologies: list[str]
    achievements: list[str]
    domain: str | None = None

class CandidateProfile(BaseModel):
    schema_version: str = "1.0"
    resume_version_id: str
    parsed_at: datetime
    parse_confidence: float
    identity: IdentityInfo
    education: list[EducationEntry]
    experience: list[ExperienceEntry]
    projects: list[ProjectEntry]
    skills: list[Skill]
    certifications: list[CertificationEntry]
    achievements: list[AchievementEntry]
    derived: DerivedFields
```

---

## Related Documents

- [`data-model.md`](./data-model.md) — `candidate_profiles` table that stores this schema
- [`../03-ai-intelligence/resume-intelligence.md`](../03-ai-intelligence/resume-intelligence.md) — pipeline that produces this schema
- [`../03-ai-intelligence/skill-intelligence.md`](../03-ai-intelligence/skill-intelligence.md) — normalisation that populates the skills array
