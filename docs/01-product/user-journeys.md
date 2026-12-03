# User Journeys

## Overview

This document maps the primary user journeys through SiraMap. Each journey is described at two levels: the user's experience (what they see and do) and the system's behaviour (what happens behind the scenes).

---

## Journey 1 — First Analysis (Core Journey)

**User:** Any persona, first time using SiraMap  
**Goal:** Get an alignment analysis between their resume and a target job

### Steps

```
1. User lands on homepage
        ↓
2. User registers / signs in
        ↓
3. User uploads resume (PDF, DOCX, or paste text)
        ↓
4. System confirms receipt → queues parsing job
        ↓
5. User pastes job description (or uploads JD file)
        ↓
6. User submits for analysis
        ↓
7. System processes:
    - Parse resume → candidate profile
    - Parse JD → requirement profile
    - Match evidence → alignment map
    - Classify gaps → prioritised gaps
    - Generate recommendations
        ↓
8. User sees Analysis Dashboard:
    - Alignment overview
    - Skill-by-skill evidence map
    - Prioritised gaps
    - Recommendations panel
        ↓
9. User drills into a specific gap
   → sees explanation + evidence source
   → sees specific recommendation
```

### System Behaviour (Behind the Scenes)

```
Upload Event
    ↓
File validation (type, size, malware scan)
    ↓
Object storage (S3/MinIO)
    ↓
Async task queued (Celery/Redis)
    ↓
Document parser extracts text
    ↓
LLM structured extraction → Pydantic schema
    ↓
Skill normalisation
    ↓
Evidence classification
    ↓
JD parsed in parallel
    ↓
Requirement profile built
    ↓
Matching engine runs (hybrid: lexical + semantic + rules)
    ↓
Gap analyser scores requirements
    ↓
Recommendation engine generates prioritised list
    ↓
Analysis stored in PostgreSQL
    ↓
Frontend polling → result delivered
    ↓
Dashboard rendered
```

---

## Journey 2 — Improve and Re-Analyse

**User:** Returning user who has updated their resume  
**Goal:** See whether the updated resume closes the gaps identified in a previous analysis

### Steps

```
1. User logs in → sees analysis history
        ↓
2. User selects a previous analysis
        ↓
3. User reviews outstanding gaps/recommendations
        ↓
4. User uploads updated resume (v2)
        ↓
5. System re-analyses against the same job description
        ↓
6. User sees comparison view:
    - Which gaps closed
    - Which evidence improved
    - What still needs work
    - Overall alignment change (v1 → v2)
```

### Value Delivered

The feedback loop is what separates SiraMap from a one-shot tool. Candidates can iterate and measure real improvement rather than guessing whether their edits mattered.

---

## Journey 3 — Multi-Role Comparison

**User:** Active job seeker evaluating fit across multiple roles  
**Goal:** Quickly compare alignment across 2–3 target jobs before deciding where to invest resume effort

### Steps

```
1. User has resume already uploaded
        ↓
2. User adds Job Description A
   → runs analysis → sees fit score + top gaps
        ↓
3. User adds Job Description B
   → runs analysis → sees fit score + top gaps
        ↓
4. User compares:
    - Role A: 78% alignment, 3 critical gaps
    - Role B: 64% alignment, 6 critical gaps
    - Role C: 85% alignment, 1 critical gap
        ↓
5. User decides to prioritise Role C application
   and reviews its specific recommendations
```

---

## Journey 4 — Understanding a Specific Gap

**User:** Any persona  
**Goal:** Understand _why_ a specific skill is marked as missing or partial

### Steps

```
1. User is on dashboard, sees "Docker — Missing Evidence"
        ↓
2. User clicks on Docker gap entry
        ↓
3. System shows:
    ┌─────────────────────────────────────────┐
    │ Docker                                  │
    │                                         │
    │ Status: Missing Evidence                │
    │                                         │
    │ Job Requirement:                        │
    │ "Experience with Docker for             │
    │  containerising ML applications"        │
    │                                         │
    │ Evidence Found in Resume: None          │
    │                                         │
    │ Recommendation (HIGH PRIORITY):         │
    │ Add a project that demonstrates         │
    │ containerisation. If you have used      │
    │ Docker but not documented it,           │
    │ describe it in your project section.    │
    │                                         │
    │ Note: Only add this if you genuinely    │
    │ have this experience.                   │
    └─────────────────────────────────────────┘
```

---

## Journey 5 — Account & Data Management

**User:** Privacy-conscious user  
**Goal:** Understand what data is stored and delete it if desired

### Steps

```
1. User navigates to Account Settings
        ↓
2. User sees:
    - What files are stored (resume versions)
    - What analyses are stored
    - Data retention policy
        ↓
3. User can:
    - Delete individual resume files
    - Delete specific analyses
    - Delete all data and account
        ↓
4. On full deletion:
    - All files removed from object storage
    - All analysis results removed from database
    - Account and PII deleted
    - Confirmation email sent
```

---

## Key UX Principles Across All Journeys

| Principle                  | Implementation                                                      |
| -------------------------- | ------------------------------------------------------------------- |
| No false confidence        | Alignment is presented as evidence strength, not a reassuring score |
| Explainability by default  | Every gap links to its source in the resume                         |
| Honesty constraint visible | Recommendations include a note when the skill is genuinely absent   |
| Progress is measurable     | Version comparison makes improvement concrete                       |
| Privacy is explicit        | Data management is a first-class journey, not hidden in settings    |
