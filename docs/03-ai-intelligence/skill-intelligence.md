# Skill Intelligence

## Purpose

Skill Intelligence is the cross-cutting subsystem that ensures skills extracted from resumes and job descriptions are comparable. Without normalisation and relationship mapping, two systems referring to the same skill with different terminology would fail to match.

This subsystem is responsible for:

1. **Skill normalisation** — mapping variant names to canonical forms
2. **Skill categorisation** — grouping skills into meaningful domains
3. **Skill relationship graph** — encoding which skills imply knowledge of other skills
4. **Evidence strength tagging** — classifying how well a skill is supported by resume content

---

## The Normalisation Problem

Real resumes and job descriptions use inconsistent terminology for identical skills.

### Examples

| Raw Input                      | Canonical Form     |
| ------------------------------ | ------------------ |
| ReactJS, React.js, React JS    | `React`            |
| PostgreSQL, Postgres, PSQL, pg | `PostgreSQL`       |
| ML, Machine Learning, ML/AI    | `Machine Learning` |
| K8s, Kubernetes                | `Kubernetes`       |
| JS, JavaScript, ES6            | `JavaScript`       |
| TensorFlow 2, TF2, tensorflow  | `TensorFlow`       |
| REST, REST API, RESTful API    | `REST APIs`        |
| Node, NodeJS, Node.js          | `Node.js`          |

Without normalisation, `PostgreSQL` in a resume and `Postgres` in a job description would not match — a false negative that degrades system accuracy.

---

## Normalisation Approach

### Layer 1 — Lookup Table (Primary)

A curated canonical skill mapping table:

```json
{
  "variants": ["ReactJS", "React.js", "React JS", "react"],
  "canonical": "React",
  "category": "frontend",
  "aliases_regex": "react(\\.?js)?\\s*"
}
```

This covers the most common variants with zero latency.

### Layer 2 — Fuzzy Matching (Fallback)

For variants not in the lookup table:

- Edit distance (Levenshtein) for minor typos
- Token-based similarity for multi-word variants

Threshold: similarity ≥ 0.85 triggers a candidate match, flagged for manual review if below 0.95.

### Layer 3 — Embedding Similarity (Edge Cases)

For completely novel skill names:

- Embed the unknown skill name
- Find nearest canonical skill by cosine similarity
- Accept if similarity > configured threshold; otherwise treat as new canonical candidate

### Curation Process

New canonical candidates discovered by Layer 2/3 are logged for periodic human review. The taxonomy is a living dataset, not a static file.

---

## Skill Categorisation

Every canonical skill belongs to a category. Categories are used for:

- Dashboard grouping (Technical Skills, Tooling, Domain Knowledge, etc.)
- Gap prioritisation (technical skills in the job's primary domain score higher)
- Evaluation reporting

### Category Taxonomy (MVP)

| Category           | Examples                                               |
| ------------------ | ------------------------------------------------------ |
| `language`         | Python, JavaScript, TypeScript, Go, Rust, Java         |
| `framework`        | FastAPI, Django, Next.js, React, Spring Boot           |
| `database`         | PostgreSQL, MySQL, MongoDB, Redis, Elasticsearch       |
| `cloud`            | AWS, GCP, Azure, Cloudflare                            |
| `devops`           | Docker, Kubernetes, Terraform, CI/CD, GitHub Actions   |
| `ml_framework`     | PyTorch, TensorFlow, Scikit-learn, Keras, Hugging Face |
| `data_engineering` | Spark, Airflow, dbt, Kafka, Flink                      |
| `nlp`              | spaCy, NLTK, Hugging Face Transformers                 |
| `concept`          | REST APIs, Microservices, Event-driven architecture    |
| `soft_skill`       | Leadership, Communication, Problem-solving             |
| `domain`           | Machine Learning, Computer Vision, NLP, FinTech        |
| `methodology`      | Agile, Scrum, TDD, CI/CD                               |

---

## Skill Relationship Graph

The relationship graph encodes which skills are evidence of other skills. This is one of the most important components for accurate matching.

### Relationship Types

| Type        | Meaning                                       | Example                         |
| ----------- | --------------------------------------------- | ------------------------------- |
| `implies`   | Having skill A is direct evidence of skill B  | PostgreSQL → SQL                |
| `related`   | Having skill A is partial evidence of skill B | Scikit-learn → Machine Learning |
| `subset_of` | Skill A is a subset of skill B's domain       | NumPy → Scientific Computing    |
| `requires`  | Skill A requires skill B to be useful         | React → JavaScript              |

### Example Graph Fragment

```
PostgreSQL
  └── implies → SQL

FastAPI
  ├── requires → Python
  └── implies → REST APIs

Scikit-learn
  ├── requires → Python
  ├── related → Machine Learning
  └── related → Statistical Modelling

React
  ├── requires → JavaScript
  └── related → TypeScript

Kubernetes
  ├── related → Docker
  └── related → DevOps
```

### How It Is Used in Matching

When a job requires `SQL` and the resume contains `PostgreSQL`:

1. Matching engine queries the relationship graph
2. `PostgreSQL` has an `implies → SQL` relationship
3. The SQL requirement is matched as `Partial` (not `Missing`)
4. Evidence source: "PostgreSQL found in skills / experience"

This prevents false negatives caused purely by terminology differences between resumes and job descriptions.

---

## Evidence Strength Classification

For each skill in the candidate profile, the system assigns an evidence strength level based on where and how the skill appears in the resume.

| Level      | Definition                                   | How Detected                                     |
| ---------- | -------------------------------------------- | ------------------------------------------------ |
| `explicit` | Named + demonstrated with measurable context | "Deployed Docker containers for 5 microservices" |
| `implicit` | Strongly implied by described work           | Using FastAPI implies Python competency          |
| `weak`     | Listed without context                       | "Skills: Docker" with no supporting experience   |
| `none`     | Not found                                    | No trace in any section                          |

### Classification Logic

```
For each skill S in the candidate profile:

1. Check if S appears in experience/project responsibilities
   with quantified outcome or technical detail
   → if yes: evidence = explicit

2. Check if S appears in experience/project descriptions
   without specific detail, OR implied by related skill
   → if yes: evidence = implicit

3. Check if S appears only in skills list
   with no supporting evidence elsewhere
   → if yes: evidence = weak

4. S not found anywhere
   → evidence = none
```

The evidence level is the key input to the matching engine's alignment scoring.

---

## Taxonomy Maintenance

The canonical skill list, category taxonomy, and relationship graph are stored as structured data (JSON / database table). They are versioned and can be updated without code changes.

Growth process:

- Automated: new variants discovered during parsing are queued for review
- Manual: engineering team reviews and approves additions weekly
- Community: future post-MVP contribution pathway

---

## Related Documents

- [`resume-intelligence.md`](./resume-intelligence.md) — where skill extraction happens
- [`job-intelligence.md`](./job-intelligence.md) — same normalisation applied to JD requirements
- [`matching-engine.md`](./matching-engine.md) — how skills and relationships feed into scoring
- [`../04-data/taxonomy.md`](../04-data/taxonomy.md) — the actual canonical skill data
