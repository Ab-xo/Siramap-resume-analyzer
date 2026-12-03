# AI Pipeline

## Overview

This document describes the end-to-end AI processing pipeline in implementation terms — how tasks flow through workers, how LLM calls are structured, how embeddings are generated and stored, and how the pipeline handles errors and retries.

This is the engineering-level view. For the conceptual design see [`../03-ai-intelligence/ai-system-overview.md`](../03-ai-intelligence/ai-system-overview.md).

---

## Pipeline Stages and Worker Mapping

```
Stage 1: Document Processing          → Parse Worker
Stage 2: Structured Extraction         → AI Worker
Stage 3: Normalisation & Embedding     → AI Worker
Stage 4: Job Description Processing    → AI Worker
Stage 5: Matching Engine               → Analysis Worker
Stage 6: Gap Analysis                  → Analysis Worker
Stage 7: Recommendation Generation     → Analysis Worker (+ AI Worker for LLM explanations)
```

---

## Stage 1 — Document Processing (Parse Worker)

**Trigger:** `parse_resume` Celery task dispatched after file upload

**Input:** `resume_version_id` (UUID)

```python
@celery_app.task(bind=True, max_retries=3)
def parse_resume(self, resume_version_id: str):
    # 1. Fetch file from object storage
    file_bytes = storage_service.get(resume_version.file_key)

    # 2. Extract raw text
    if resume_version.file_type == "pdf":
        raw_text = pdf_parser.extract(file_bytes)
        if len(raw_text.strip()) < 100:
            raw_text = ocr_parser.extract(file_bytes)  # OCR fallback
    elif resume_version.file_type == "docx":
        raw_text = docx_parser.extract(file_bytes)

    # 3. Segment into sections
    sections = document_segmenter.segment(raw_text)

    # 4. Store raw text, dispatch extraction
    resume_repo.update_raw_text(resume_version_id, raw_text)
    extract_candidate_profile.delay(resume_version_id, sections)
```

**Error handling:**

- File read failure → retry up to 3 times, then mark `failed`
- Empty text extraction → trigger OCR; if OCR also empty → mark `partial`

---

## Stage 2 — Structured Extraction (AI Worker)

**Trigger:** `extract_candidate_profile` Celery task

**Input:** `resume_version_id`, segmented sections dict

LLM call structure:

```python
def extract_candidate_profile(resume_version_id: str, sections: dict) -> CandidateProfile:
    prompt = build_extraction_prompt(sections)

    response = openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": EXTRACTION_SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},
        temperature=0.0   # deterministic extraction
    )

    raw_json = response.choices[0].message.content

    # Validate against Pydantic schema — reject if invalid
    try:
        profile = CandidateProfile.model_validate_json(raw_json)
    except ValidationError as e:
        if attempt < MAX_RETRIES:
            return extract_candidate_profile.retry(...)
        raise ExtractionFailedError(str(e))

    return profile
```

Key constraints:

- `temperature=0.0` — extraction must be deterministic
- `response_format: json_object` — forces structured output mode
- Pydantic validation is mandatory — raw LLM JSON is never stored directly
- Retry on schema violation, not on content disagreement

---

## Stage 3 — Normalisation & Embedding (AI Worker)

After profile extraction:

```python
def normalise_and_embed(resume_version_id: str, profile: CandidateProfile):

    # 1. Normalise skills via taxonomy lookup
    normalised_profile = skill_normaliser.normalise(profile)

    # 2. Classify evidence strength per skill
    normalised_profile = evidence_classifier.classify(normalised_profile)

    # 3. Generate embeddings for semantic matching
    texts_to_embed = []
    for exp in normalised_profile.experience:
        for bullet in exp.responsibilities:
            texts_to_embed.append({
                "content_type": "experience_bullet",
                "entity": exp.company,
                "text": bullet
            })
    for project in normalised_profile.projects:
        texts_to_embed.append({
            "content_type": "project_description",
            "entity": project.name,
            "text": project.description
        })

    # Batch embed (up to 100 texts per call)
    embeddings = embedding_engine.embed_batch(
        [t["text"] for t in texts_to_embed],
        model="text-embedding-3-small"
    )

    # 4. Store profile and embeddings
    profile_repo.save(resume_version_id, normalised_profile)
    embedding_repo.save_batch(resume_version_id, texts_to_embed, embeddings)
    resume_version_repo.update_status(resume_version_id, "complete")
```

Embedding batch strategy:

- OpenAI `text-embedding-3-small`: 1536 dimensions, cheap, fast
- Batch up to 100 texts per API call to minimise latency and cost
- Embeddings stored in `embeddings` table via `pgvector`

---

## Stage 4 — Job Description Processing (AI Worker)

**Trigger:** `process_job_description` Celery task (dispatched when user submits JD)

Same extraction pattern as resume, but using the job extraction prompt and `JobProfile` Pydantic schema.

JD embeddings: requirement context sentences are embedded at this stage and stored for use in semantic matching.

---

## Stage 5 — Matching Engine (Analysis Worker)

**Trigger:** `run_analysis` Celery task

```python
def run_analysis(analysis_id: str):
    # Load profiles
    candidate = profile_repo.get_by_resume_version(analysis.resume_version_id)
    job = job_profile_repo.get(analysis.job_profile_id)
    candidate_embeddings = embedding_repo.get_by_resume_version(analysis.resume_version_id)

    # Run matching for each requirement
    matches = []
    for requirement in job.required_skills + job.preferred_skills:
        match = matching_engine.match(
            requirement=requirement,
            candidate=candidate,
            candidate_embeddings=candidate_embeddings
        )
        matches.append(match)

    # Store skill matches
    skill_match_repo.save_batch(analysis_id, matches)
```

Matching engine internals: see [`../03-ai-intelligence/matching-engine.md`](../03-ai-intelligence/matching-engine.md)

---

## Stage 6 — Gap Analysis (Analysis Worker)

```python
def run_gap_analysis(analysis_id: str, matches: list[SkillMatch]):
    gaps = gap_analyser.analyse(
        matches=matches,
        seniority=job.role.seniority
    )

    gap_repo.save_batch(analysis_id, gaps)

    # Dispatch explanation generation for each gap (async LLM calls)
    for gap in gaps:
        generate_gap_explanation.delay(str(gap.id))
```

---

## Stage 7 — Explanation & Recommendation Generation (AI Worker)

Gap explanations use an LLM grounded on structured data only:

```python
def generate_gap_explanation(gap_id: str):
    gap = gap_repo.get(gap_id)

    prompt = f"""
    You are a professional career analyst.
    Generate a clear, honest explanation for this skill gap.
    Use only the information provided. Do not invent evidence.

    Skill: {gap.canonical_name}
    Job requirement: {gap.job_context}
    Evidence found: {gap.evidence_found or 'None'}
    Gap type: {gap.gap_type}
    Severity: {gap.severity}

    Write 2-3 sentences maximum.
    """

    response = openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,  # slight variation for naturalness, not creativity
        max_tokens=150
    )

    explanation = response.choices[0].message.content
    gap_repo.update_explanation(gap_id, explanation)

    # Generate recommendation from gap
    recommendation = recommendation_engine.generate(gap, explanation)
    recommendation_repo.save(recommendation)
```

Once all gaps and recommendations are generated:

```python
analysis_repo.update_status(analysis_id, "complete")
analysis_repo.update_alignment_summary(analysis_id, computed_summary)
```

---

## LLM Model Selection

| Task                         | Model         | Reason                                |
| ---------------------------- | ------------- | ------------------------------------- |
| Resume structured extraction | `gpt-4o-mini` | Complex reasoning, schema enforcement |
| JD structured extraction     | `gpt-4o-mini` | Same                                  |
| Gap explanation generation   | `gpt-4o-mini` | Short text, low cost                  |
| Recommendation generation    | `gpt-4o-mini` | Short text, low cost                  |

All model names are configurable via environment variables. Switching models requires no code changes.

---

## Cost Management

| Call Type                   | Approx. Tokens          | Approx. Cost per Analysis |
| --------------------------- | ----------------------- | ------------------------- |
| Resume extraction           | ~3000 in + ~1500 out    | ~$0.003                   |
| JD extraction               | ~2000 in + ~1000 out    | ~$0.002                   |
| Gap explanations (×10 avg)  | ~300 in + ~100 out each | ~$0.004                   |
| Embeddings (resume bullets) | ~5000 tokens            | ~$0.0001                  |
| **Total per analysis**      |                         | **~$0.009**               |

Estimates based on `gpt-4o-mini` pricing at time of writing. Token budgets are enforced via `max_tokens` on all calls.

---

## Prompt Engineering Standards

All prompts follow these rules:

1. System prompt defines role and constraints (especially the honesty constraint)
2. User prompt contains only structured data — never raw resume text in analysis prompts
3. Temperature = 0.0 for extraction calls (deterministic)
4. Temperature = 0.3 for explanation calls (natural variation)
5. Every prompt includes: "Do not invent information not present in the provided data."

Prompts are versioned in `app/intelligence/prompts/` as string constants. Changing a prompt increments the prompt version tag stored with the analysis.

---

## Related Documents

- [`../03-ai-intelligence/ai-system-overview.md`](../03-ai-intelligence/ai-system-overview.md) — conceptual design
- [`backend-architecture.md`](./backend-architecture.md) — Celery worker setup
- [`../06-security/ai-safety.md`](../06-security/ai-safety.md) — prompt injection defence
- [`../07-evaluation/ai-metrics.md`](../07-evaluation/ai-metrics.md) — measuring pipeline quality
