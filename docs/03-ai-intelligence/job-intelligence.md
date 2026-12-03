# Job Intelligence

## Purpose

Job Intelligence is the subsystem responsible for converting an unstructured job description (JD) into a structured requirement profile that the matching engine can reason about.

The output is the **Job Requirement Profile** — a validated JSON object capturing everything the role demands, with requirements classified by type and importance.

---

## Input

Accepted formats:

- Plain text pasted by the user (primary)
- PDF or DOCX upload (secondary, P1)

Job descriptions vary significantly in structure, terminology, and completeness. The system must handle all realistic formats gracefully.

---

## Processing Pipeline

```
Raw Job Description Text
        ↓
1. Input Validation
   - Minimum length check (< 50 words → prompt user to add more detail)
   - Language detection (English only for MVP)
        ↓
2. Structured Extraction (LLM)
   - Role and seniority detection
   - Responsibilities extraction
   - Skill extraction with type classification (required / preferred)
   - Education and experience requirements
   - Domain knowledge requirements
   - Output validated against Pydantic schema
        ↓
3. Skill Normalisation
   - Map extracted skills to canonical forms
   - Apply same normalisation used in resume parsing
        ↓
4. Requirement Classification
   - Required vs preferred (explicit language detection + inference)
   - Hard requirements vs soft preferences
   - Domain-specific vs transferable skills
        ↓
5. Seniority Inference
   - Extract explicit seniority signals ("Senior", "5+ years", "lead")
   - Compute derived seniority level
        ↓
6. Job Profile Assembly & Storage
   - Validated profile stored in PostgreSQL
   - Linked to the analysis record
```

---

## Extracted Fields

### Role Identity

```json
{
  "title": "string",
  "seniority": "entry | junior | mid | senior | staff | principal | lead | manager",
  "department": "string | null",
  "employment_type": "full_time | part_time | contract | internship | null",
  "remote_policy": "remote | hybrid | onsite | null"
}
```

### Skill Requirements

```json
{
  "required_skills": [
    {
      "canonical_name": "string",
      "raw_name": "string",
      "category": "string",
      "importance": "required",
      "context": "string (sentence from JD that mentions this skill)"
    }
  ],
  "preferred_skills": [
    {
      "canonical_name": "string",
      "raw_name": "string",
      "category": "string",
      "importance": "preferred",
      "context": "string"
    }
  ]
}
```

### Experience Requirements

```json
{
  "min_years_experience": "integer | null",
  "experience_notes": "string | null",
  "domain_experience": ["string"]
}
```

### Education Requirements

```json
{
  "required_degree": "string | null",
  "preferred_degree": "string | null",
  "field_of_study": ["string"],
  "degree_required": "boolean"
}
```

### Responsibilities

```json
{
  "responsibilities": ["string"],
  "key_deliverables": ["string"]
}
```

---

## Required vs Preferred Classification

Detecting whether a skill is required or preferred is non-trivial. The system uses:

**Explicit signal detection:**

| Language Pattern                             | Classification               |
| -------------------------------------------- | ---------------------------- |
| "Must have", "Required", "You must"          | `required`                   |
| "Nice to have", "Preferred", "Bonus", "Plus" | `preferred`                  |
| "Experience with X" (no qualifier)           | Inferred from position in JD |

**Position-based inference:**

- Skills appearing in a "Requirements" or "Qualifications" section → `required`
- Skills appearing in a "Nice to Have" or "Bonus" section → `preferred`
- Skills in a flat unstructured list → classified by LLM reasoning with context

**Ambiguity handling:**
When classification is uncertain, the system defaults to `required` and flags the skill with `classification_confidence: low`. This is conservative — it is better to surface a false required gap than to miss a genuine one.

---

## Seniority Inference

Seniority affects how the matching engine weights gaps. A missing skill that is critical for a senior role may be acceptable for an entry role.

Signals used:

- Explicit title keywords: "Senior", "Junior", "Staff", "Principal", "Lead", "Manager"
- Years of experience requirement: 0–2y → entry/junior, 3–5y → mid, 5–8y → senior, 8y+ → staff/principal
- Responsibility complexity: managing teams, owning systems, defining architecture → senior+

---

## Handling Poorly Structured JDs

Many real-world job descriptions are poorly formatted. Common issues handled:

| Issue                                        | Handling                                                |
| -------------------------------------------- | ------------------------------------------------------- |
| No section headers                           | LLM classifies by content context                       |
| Skills mixed into responsibilities           | Extracted and re-classified                             |
| Duplicate skills under different names       | Normalisation deduplicates                              |
| Vague requirements ("experience with cloud") | Flagged as low-specificity; not discarded               |
| Very short JDs (< 100 words)                 | User warned; extraction attempted with lower confidence |
| Extremely long JDs (> 5000 words)            | Chunked before extraction; results merged               |

---

## Confidence Scoring

Each extracted requirement carries a `confidence` field (0.0–1.0) reflecting extraction certainty. This is used by the matching engine to weight requirements appropriately. Low-confidence requirements are displayed differently in the dashboard.

---

## Related Documents

- [`skill-intelligence.md`](./skill-intelligence.md) — normalisation applied to JD skills
- [`matching-engine.md`](./matching-engine.md) — how the job profile is used in matching
- [`../04-data/job-schema.md`](../04-data/job-schema.md) — full JSON schema for the job requirement profile
