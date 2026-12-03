# Product Scope

## Scope Philosophy

Scope decisions for SiraMap follow one principle: build the intelligence depth first, then expand surface breadth. It is better to do resume-to-job analysis exceptionally well than to offer ten mediocre features.

---

## MVP Scope — What Is Included

### Authentication & User Management

- User registration and login
- Secure session management
- Account deletion (including all associated data)

### Resume Management

- Upload resume: PDF, DOCX, plain text
- Store resume securely (object storage, not database blob)
- Support multiple resume versions per user
- View upload history

### Resume Parsing & Candidate Profile

- Extract: name, contact info, education, experience, projects, skills, certifications, achievements
- Build structured candidate profile from extracted data
- Normalise skills to canonical forms (e.g. `ReactJS` → `React`)
- Classify evidence strength per skill (explicit / implicit / weak / none)

### Job Description Analysis

- Input: paste text or upload file
- Extract: role, seniority, required skills, preferred skills, responsibilities, education requirements, domain knowledge
- Build structured job requirement profile

### Evidence Matching

- Map candidate evidence to each job requirement
- Score alignment per requirement (strong / moderate / partial / missing)
- Identify evidence source for each match (which section, which bullet)

### Gap Analysis

- List missing requirements (no evidence at all)
- List partial requirements (weak or ambiguous evidence)
- Explain _why_ each gap exists with reference to the resume

### Recommendations

- Prioritised list: HIGH / MEDIUM / LOW
- Each recommendation links to a specific gap and its evidence source
- Recommendations improve representation of existing skills — they do not invent new ones

### Analysis Dashboard

- Visual alignment summary (not a single ATS score)
- Per-requirement breakdown with evidence indicators
- Prioritised gap list
- Recommendation panel

---

## MVP Scope — What Is Explicitly Excluded

The following are **not** in MVP scope. They are documented here to prevent scope creep during development.

| Feature                                                 | Reason Excluded                                    |
| ------------------------------------------------------- | -------------------------------------------------- |
| Resume templates / designer                             | Different product category; not our differentiator |
| Cover letter generator                                  | Post-MVP content feature                           |
| AI career coach / chat                                  | Requires different UX and evaluation approach      |
| Job board / listings                                    | Third-party integration complexity; not core       |
| LinkedIn import or automation                           | Terms of service risk; post-MVP                    |
| Interview simulator                                     | Separate product domain                            |
| Automatic job applications                              | Ethical and ToS concerns                           |
| Mobile application (native)                             | Responsive web is sufficient for MVP               |
| Social / sharing features                               | Post-MVP community consideration                   |
| Multi-language support                                  | Post-MVP internationalisation                      |
| Complex recommendation engine (courses, certifications) | Learning marketplace is post-MVP                   |

---

## Post-MVP Roadmap Items

These features are architecturally planned but not built in the initial release:

### Phase A — Profile Persistence

- Persistent candidate profile that survives across multiple resume uploads
- Profile enrichment from multiple sources

### Phase B — Career Tracking

- Application tracking (saved jobs, status, notes)
- Resume performance history across roles applied

### Phase C — Recommendations Intelligence

- Learning resource recommendations mapped to specific skill gaps
- Portfolio project recommendations ("build X to demonstrate Docker")

### Phase D — Advanced AI

- Agentic analysis pipeline with specialised sub-agents
- Knowledge graph for skill relationships
- Proactive job-fit scoring against a saved list of roles

### Phase E — Platform Expansion

- API access for career coaching integrations
- Bootcamp / institution partnerships
- B2B product for recruiters (separate product line)

---

## Domain Focus

**MVP targets technical / engineering roles.**

Reason: The skill taxonomy, evidence patterns, and matching logic are more clearly defined in technology roles. This allows better evaluation of system accuracy. Non-technical domains (marketing, healthcare, law) will be addressed post-MVP once the core system is validated.

---

## Constraints

| Constraint               | Detail                                                                                   |
| ------------------------ | ---------------------------------------------------------------------------------------- |
| Honesty constraint       | System must never suggest adding skills the candidate does not have                      |
| Evidence-first principle | Every recommendation must trace to a specific gap in the evidence                        |
| No hallucination         | AI outputs must be validated against structured extraction before surfacing to user      |
| Data minimisation        | Only data necessary for analysis is retained; raw resume files can be deleted on request |
