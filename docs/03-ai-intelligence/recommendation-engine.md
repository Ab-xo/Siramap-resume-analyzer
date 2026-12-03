# Recommendation Engine

## Purpose

The Recommendation Engine converts the structured gap analysis into a prioritised, actionable, and honest set of recommendations presented to the candidate.

Recommendations are the product's most user-facing AI output. They must be:

- **Specific** — tied to a named requirement and its evidence state
- **Prioritised** — ranked so the candidate knows where to start
- **Honest** — never suggest fabricating skills
- **Actionable** — tell the candidate exactly what to do

---

## Input

The full gap analysis output:

```
List of gaps with:
  - canonical skill name
  - importance (required / preferred)
  - severity (critical / significant / moderate / minor)
  - gap type (absent / under_represented / implicit_only / experience_gap)
  - priority score
  - priority band (HIGH / MEDIUM / LOW)
  - explanation text
  - alignment score
  - evidence found (or null)
```

---

## Recommendation Types

Each recommendation belongs to one of four types, derived from the gap type:

### Type 1 — Improve Representation (gap_type: under_represented)

The candidate has the experience but has not described it well enough to be recognised.

**Trigger:** `gap_type = under_represented`

**Action:** Guide the candidate to rewrite an existing section with more specificity and evidence.

**Example:**

```
Python is present in your skills section but is not mentioned in any experience
or project description. Add Python explicitly to the project where you used it
and describe what you built with it.
```

---

### Type 2 — Add Missing Evidence (gap_type: implicit_only)

The candidate's related skills imply the required skill but they have never explicitly mentioned it.

**Trigger:** `gap_type = implicit_only`

**Action:** Encourage the candidate to explicitly name the skill if they have genuinely used it.

**Example:**

```
SQL is implied by your PostgreSQL experience but is not mentioned by name.
If you have written SQL queries (which working with PostgreSQL requires), say so
directly in your experience descriptions.
```

---

### Type 3 — Genuine Skill Gap (gap_type: absent)

The skill is required and there is no evidence of it anywhere.

**Trigger:** `gap_type = absent`

**Action:** Honestly state the gap. If the candidate wants to close it, suggest direction — but never fabricate.

**Example:**

```
Docker is required for this role and no evidence was found in your resume.
This is a genuine gap. If you want to address it, containerise one of your
existing projects using Docker and document it. Do not add Docker to your
skills section if you have not yet done this.
```

---

### Type 4 — Experience Depth (gap_type: experience_gap)

The skill exists but the depth or duration of evidence is insufficient for the role's seniority level.

**Trigger:** `gap_type = experience_gap`

**Action:** Acknowledge the gap is about depth, not presence. Guide toward evidence that shows scale, complexity, or duration.

**Example:**

```
Machine Learning experience is present but the role expects production-level
ML deployment experience. Your projects show model training but not serving
at scale. If you have deployed models to a real endpoint, describe the setup,
scale, and outcome in your project section.
```

---

## Prioritisation Logic

Recommendations are sorted by the same priority score computed in gap analysis. The output is grouped into three bands:

```
HIGH PRIORITY
─────────────
1. Docker — Genuine skill gap (required, critical)
2. AWS — Genuine skill gap (required, critical)
3. SQL — Add missing evidence (required, significant)

MEDIUM PRIORITY
─────────────────
4. Model Deployment — Experience depth (required, moderate)
5. CI/CD — Improve representation (preferred, significant)

LOW PRIORITY
──────────────
6. Communication — Genuine skill gap (preferred, minor)
7. Resume formatting — Polish (not gap-related)
```

The candidate sees HIGH first. This is the order that maximises impact if they act on the list.

---

## Honesty Constraint Enforcement

The recommendation engine enforces one absolute rule:

> **No recommendation may suggest adding a skill to a resume without evidence.**

Implementation:

```python
def generate_recommendation(gap: Gap) -> Recommendation:
    if gap.gap_type == "absent":
        # Never say "add this skill" — say "this is missing"
        template = ABSENT_TEMPLATE
        include_fabrication_warning = True
    elif gap.gap_type == "under_represented":
        # Say "you have this — describe it better"
        template = IMPROVE_REPRESENTATION_TEMPLATE
        include_fabrication_warning = False
    elif gap.gap_type == "implicit_only":
        # Say "you have a related skill — name this one explicitly if true"
        template = EXPLICIT_NAMING_TEMPLATE
        include_fabrication_warning = True  # Still flag: only if genuinely true
    elif gap.gap_type == "experience_gap":
        template = DEPTH_TEMPLATE
        include_fabrication_warning = False
```

All templates for `absent` gaps include a statement such as:

> "Only add this to your resume if you genuinely have this experience."

---

## Recommendation Output Structure

```json
{
  "recommendation_id": "uuid",
  "gap_id": "uuid",
  "canonical_name": "Docker",
  "priority": "HIGH",
  "priority_score": 0.92,
  "type": "genuine_gap",
  "title": "Docker — Required skill with no evidence",
  "body": "Docker is required for this role and no evidence was found...",
  "honesty_note": "Only add Docker to your resume if you genuinely have this experience.",
  "action_suggestion": "Containerise one of your existing projects using Docker and document it in your projects section.",
  "related_requirement": {
    "canonical_name": "Docker",
    "importance": "required",
    "job_context": "Experience with Docker for containerising ML applications"
  }
}
```

---

## Resume Improvement Suggestions

For `under_represented` gaps, the engine can generate a specific before/after suggestion:

**Before (candidate's current text):**

```
Built a machine learning project.
```

**After (suggested improvement):**

```
Developed a binary classification model using Python and Scikit-learn to predict
customer churn, achieving 87% accuracy on a holdout test set.
```

The "after" text is generated only from:

- Information already present in the resume
- Information inferable from related context in the same section

It never introduces facts not present in the source.

---

## Related Documents

- [`gap-analysis.md`](./gap-analysis.md) — produces the input consumed by this engine
- [`../02-requirements/functional-requirements.md`](../02-requirements/functional-requirements.md) — REC requirements
- [`../07-evaluation/ai-metrics.md`](../07-evaluation/ai-metrics.md) — recommendation quality metrics
