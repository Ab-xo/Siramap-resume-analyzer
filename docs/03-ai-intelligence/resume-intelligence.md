# Resume Intelligence

## Purpose

Resume Intelligence is the subsystem responsible for transforming an unstructured resume document into a structured, normalised candidate profile that downstream components can reason about.

The output of this subsystem is the **Candidate Profile** — a validated JSON object representing everything the system knows about the candidate from their resume.

---

## Input

Accepted formats:

- PDF (most common)
- DOCX (Microsoft Word)
- Plain text (pasted directly)

Constraints:

- Maximum file size: 10 MB
- Files must pass type validation and basic content checks before processing begins

---

## Processing Pipeline

```
Raw File (PDF / DOCX / TXT)
        ↓
1. File Validation
   - Type check (magic bytes, not just extension)
   - Size check
   - Basic content check (not empty, not binary garbage)
        ↓
2. Text Extraction
   - PDF: PyMuPDF or pdfplumber
   - DOCX: python-docx
   - TXT: direct read
   - OCR fallback: pytesseract (for scanned PDFs)
        ↓
3. Document Segmentation
   - Identify sections: Contact, Summary, Experience, Education,
     Projects, Skills, Certifications, Achievements
   - Handles non-standard layouts and ordering
        ↓
4. Structured Extraction (LLM)
   - Each section fed to LLM with schema enforcement
   - Output validated against Pydantic model
   - Failed extractions retried up to 2 times, then flagged
        ↓
5. Skill Normalisation
   - Map all extracted skills to canonical forms
   - Apply skill relationship graph
   - Tag evidence strength per skill
        ↓
6. Candidate Profile Assembly
   - Combine all extracted sections into unified profile
   - Compute derived fields (career level, years of experience)
        ↓
7. Storage
   - Profile stored as JSON in PostgreSQL
   - Linked to resume version record
```

---

## Extracted Fields

### Contact & Identity

```json
{
  "name": "string",
  "email": "string",
  "phone": "string | null",
  "location": "string | null",
  "linkedin": "string | null",
  "github": "string | null",
  "website": "string | null"
}
```

### Education

```json
[
  {
    "institution": "string",
    "degree": "string",
    "field": "string",
    "start_date": "string | null",
    "end_date": "string | null",
    "gpa": "float | null",
    "highlights": ["string"]
  }
]
```

### Work Experience

```json
[
  {
    "company": "string",
    "role": "string",
    "start_date": "string | null",
    "end_date": "string | null",
    "is_current": "boolean",
    "responsibilities": ["string"],
    "technologies": ["string"],
    "achievements": ["string"]
  }
]
```

### Projects

```json
[
  {
    "name": "string",
    "description": "string",
    "technologies": ["string"],
    "url": "string | null",
    "highlights": ["string"]
  }
]
```

### Skills

```json
[
  {
    "canonical_name": "string",
    "raw_name": "string",
    "category": "string",
    "evidence_strength": "explicit | implicit | weak | none",
    "evidence_sources": ["section + excerpt"]
  }
]
```

---

## Evidence Classification

The system classifies how well each skill is evidenced in the resume. This is not binary.

| Level      | Definition                                     | Example                                                |
| ---------- | ---------------------------------------------- | ------------------------------------------------------ |
| `explicit` | Skill is named and demonstrated with specifics | "Deployed ML model using Docker on AWS EC2"            |
| `implicit` | Skill is strongly implied by context           | Using FastAPI implies Python and REST API knowledge    |
| `weak`     | Skill is mentioned without context             | "Familiar with Docker" or skill listed with no backing |
| `none`     | No trace of the skill found                    | Requirement exists; resume is silent                   |

This classification feeds directly into the matching engine's evidence strength multiplier.

---

## Document Segmentation Strategy

Resumes do not follow a standard format. The segmentation system handles:

- Section headers in various forms ("Work Experience", "EXPERIENCE", "Professional Background")
- Missing section headers (implicit section boundaries from content patterns)
- Non-standard ordering (e.g. education before experience)
- Mixed content within sections

Approach:

1. Regex-based header detection (fast, handles common patterns)
2. LLM-assisted classification for ambiguous segments
3. Fallback: treat entire document as unstructured text for extraction

---

## OCR Handling

Some uploaded PDFs are scanned images rather than text-layer PDFs. The system:

1. Attempts text extraction with standard parser
2. If extracted text is below a minimum character threshold, triggers OCR
3. OCR via pytesseract (Tesseract backend)
4. OCR results carry a lower confidence flag in the candidate profile

Note: OCR quality degrades with poor scan quality. This is documented in the extracted profile metadata.

---

## Error Handling

| Error Type                      | Behaviour                                                                 |
| ------------------------------- | ------------------------------------------------------------------------- |
| Unsupported file type           | Rejected at upload; never enters pipeline                                 |
| File too large                  | Rejected at upload                                                        |
| Text extraction failure         | Job marked `failed`; user notified                                        |
| LLM extraction schema violation | Retried up to 2 times; if persistent, partial profile stored with warning |
| Empty extraction result         | Job marked `partial`; user informed of sections that could not be read    |

---

## Derived Fields

After extraction, the system computes:

| Field                    | How Computed                                                           |
| ------------------------ | ---------------------------------------------------------------------- |
| `total_years_experience` | Sum of duration across experience entries                              |
| `career_level`           | Rule-based: entry (0–2y), mid (2–5y), senior (5–10y), principal (10y+) |
| `primary_domain`         | Most frequent technology category across experience and projects       |
| `skill_count`            | Count of canonical skills with evidence ≥ `implicit`                   |

---

## Related Documents

- [`skill-intelligence.md`](./skill-intelligence.md) — skill normalisation and evidence tagging detail
- [`../04-data/resume-schema.md`](../04-data/resume-schema.md) — full JSON schema for the candidate profile
- [`../06-security/pii-handling.md`](../06-security/pii-handling.md) — how PII in resume is handled and protected
