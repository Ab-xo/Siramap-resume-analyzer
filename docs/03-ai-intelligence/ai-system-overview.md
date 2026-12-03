# AI System Overview

## Philosophy

SiraMap is not an AI wrapper. It is an AI system.

The difference matters:

```
AI Wrapper (what we avoid):
Resume Text → LLM Prompt → Answer

AI System (what we build):
Resume Text
    ↓
Document Parser
    ↓
Structured Extraction (LLM with schema enforcement)
    ↓
Validation & Normalisation
    ↓
Candidate Knowledge Model
    ↓
Job Requirement Model
    ↓
Hybrid Matching Engine (lexical + semantic + rules)
    ↓
Evidence Strength Classification
    ↓
Gap Analysis
    ↓
LLM Reasoning (explanation generation)
    ↓
Validation Gate
    ↓
Recommendation Engine
    ↓
Stored, Retrievable Analysis
```

Every stage is discrete, testable, and replaceable. The LLM participates in two roles: structured extraction and natural language explanation generation. It does not control the flow or make unvalidated claims.

---

## AI Component Map

```
┌─────────────────────────────────────────────────────────┐
│                    AI Intelligence Layer                │
│                                                         │
│  ┌─────────────────┐      ┌─────────────────────────┐  │
│  │ Resume          │      │ Job Description         │  │
│  │ Intelligence    │      │ Intelligence            │  │
│  │                 │      │                         │  │
│  │ • PDF/DOCX parse│      │ • JD text parsing       │  │
│  │ • Section detect│      │ • Requirement extract   │  │
│  │ • LLM extraction│      │ • Seniority detection   │  │
│  │ • Normalisation │      │ • Required vs preferred │  │
│  └────────┬────────┘      └────────────┬────────────┘  │
│           │                            │               │
│           ▼                            ▼               │
│  ┌─────────────────────────────────────────────────┐   │
│  │              Skill Intelligence                 │   │
│  │                                                 │   │
│  │  • Skill normalisation (ReactJS → React)        │   │
│  │  • Canonical skill mapping                      │   │
│  │  • Skill relationship graph                     │   │
│  │  • Evidence classification                      │   │
│  └─────────────────────┬───────────────────────────┘   │
│                        │                               │
│                        ▼                               │
│  ┌─────────────────────────────────────────────────┐   │
│  │              Matching Engine                    │   │
│  │                                                 │   │
│  │  • Lexical similarity (BM25 / TF-IDF)           │   │
│  │  • Semantic similarity (embeddings + cosine)    │   │
│  │  • Structural rules (required vs preferred)     │   │
│  │  • Hybrid scoring and ranking                   │   │
│  └─────────────────────┬───────────────────────────┘   │
│                        │                               │
│                        ▼                               │
│  ┌──────────────────────────────────────────────────┐  │
│  │               Gap Analysis Engine                │  │
│  │                                                  │  │
│  │  • Evidence gap classification                   │  │
│  │  • Priority scoring                              │  │
│  │  • Explanation generation (LLM)                  │  │
│  └─────────────────────┬────────────────────────────┘  │
│                        │                               │
│                        ▼                               │
│  ┌──────────────────────────────────────────────────┐  │
│  │            Recommendation Engine                 │  │
│  │                                                  │  │
│  │  • Priority ranking (HIGH / MEDIUM / LOW)        │  │
│  │  • Honesty constraint enforcement                │  │
│  │  • Evidence improvement vs genuine gap routing   │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

---

## AI Technology Components

### Large Language Models (LLM)

Used for:

- Structured information extraction from resume text (with JSON schema enforcement)
- Structured information extraction from job descriptions
- Natural language explanation generation for gaps and recommendations

Not used for:

- Making match/no-match decisions (that is the matching engine's job)
- Producing scores directly (scores are computed from structured data)
- Controlling pipeline flow (pipeline is deterministic)

Key practices:

- All LLM outputs that feed into analysis must conform to a Pydantic schema
- Outputs failing schema validation are retried or flagged, never passed through raw
- Prompt injection from uploaded documents is mitigated by sanitisation and context isolation

---

### Embeddings

Used for:

- Semantic similarity between candidate skill evidence and job requirements
- Identifying implicit skill matches (e.g. "built REST API" ↔ "API development")
- Powering the semantic leg of the hybrid matching engine

Storage:

- Embeddings stored in PostgreSQL via `pgvector` extension
- Avoids a separate vector database for MVP

Model selection:

- OpenAI `text-embedding-3-small` for cost efficiency at MVP
- Evaluated and replaceable per performance benchmarks

---

### NLP Components

Used for:

- Named Entity Recognition (NER): extract technologies, companies, roles, institutions
- Text classification: classify resume sections (experience, education, projects)
- Keyword extraction: surface relevant terms for lexical matching
- Entity normalisation: map variants to canonical forms

Libraries considered:

- spaCy (lightweight NER, entity extraction)
- Hugging Face transformers (for fine-tuned classification if needed post-MVP)

---

### Hybrid Retrieval & Matching

The matching engine combines three signals:

| Signal            | Method                                  | Weight       |
| ----------------- | --------------------------------------- | ------------ |
| Lexical           | BM25 / TF-IDF keyword overlap           | Configurable |
| Semantic          | Cosine similarity on embeddings         | Configurable |
| Structural        | Rules: required vs preferred, seniority | Configurable |
| Evidence strength | Classification from extraction          | Multiplier   |

This is not a single model. It is a weighted combination of independent signals validated against a benchmark dataset.

---

## What Requires an LLM vs What Does Not

| Task                            | Approach                          | Reason                                      |
| ------------------------------- | --------------------------------- | ------------------------------------------- |
| Extract skills from resume text | LLM (structured output)           | Unstructured, context-dependent             |
| Extract job requirements        | LLM (structured output)           | Unstructured, varied formats                |
| Normalise "ReactJS" to "React"  | Rule-based + lookup table         | Deterministic, fast, cheap                  |
| Compute skill match score       | Hybrid engine                     | Measurable, testable, no hallucination risk |
| Explain a specific gap          | LLM (grounded in structured data) | Natural language generation from facts      |
| Prioritise recommendations      | Rules + scoring                   | Deterministic, auditable                    |
| Detect evidence strength        | Classification (rules + LLM)      | Requires context understanding              |

---

## AI Evaluation

Every AI component has a measurable quality target. See:

- [`../07-evaluation/ai-metrics.md`](../07-evaluation/ai-metrics.md)
- [`../07-evaluation/matching-evaluation.md`](../07-evaluation/matching-evaluation.md)
- [`../07-evaluation/test-datasets.md`](../07-evaluation/test-datasets.md)

No AI component ships without a benchmark result. The question "does this work?" is always answered with data, not intuition.

---

## AI Safety

The system enforces three non-negotiable constraints:

1. **No hallucination propagation** — AI outputs claiming evidence that is not in the resume are blocked before surfacing to the user
2. **No fabrication in recommendations** — the system never suggests adding a skill the candidate cannot evidence
3. **Prompt injection isolation** — uploaded documents are treated as untrusted data, sanitised before LLM context injection

See [`../06-security/ai-safety.md`](../06-security/ai-safety.md) for full details.
