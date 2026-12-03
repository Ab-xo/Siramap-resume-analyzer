# User Stories

## Format

```
As a [user type],
I want to [action],
So that [outcome].
```

Stories are grouped by module and tagged with a priority (P0 = MVP critical, P1 = MVP important, P2 = post-MVP).

---

## Authentication & Account

| ID         | Story                                                                                                                                                | Priority |
| ---------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| US-AUTH-01 | As a new user, I want to register with my email and a password, so that I have a secure personal account.                                            | P0       |
| US-AUTH-02 | As a returning user, I want to log in to my account, so that I can access my resumes and past analyses.                                              | P0       |
| US-AUTH-03 | As a user who forgot my password, I want to request a reset link by email, so that I can regain access to my account.                                | P1       |
| US-AUTH-04 | As a privacy-conscious user, I want to permanently delete my account and all associated data, so that no personal information remains in the system. | P0       |

---

## Resume Management

| ID        | Story                                                                                                                                         | Priority |
| --------- | --------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| US-RES-01 | As a candidate, I want to upload my resume as a PDF, so that the system can read my experience without manual entry.                          | P0       |
| US-RES-02 | As a candidate, I want to upload my resume as a DOCX file, so that I am not forced to convert formats before using the platform.              | P0       |
| US-RES-03 | As a candidate, I want to paste my resume text directly, so that I can use the platform without a file upload.                                | P0       |
| US-RES-04 | As a candidate, I want to see all my uploaded resume versions, so that I can track what I have submitted over time.                           | P1       |
| US-RES-05 | As a candidate, I want to delete a specific resume version, so that I can remove outdated documents.                                          | P0       |
| US-RES-06 | As a candidate, I want to upload a new resume version for the same profile, so that I can improve my resume without losing previous analyses. | P1       |

---

## Job Description Analysis

| ID        | Story                                                                                                                                                              | Priority |
| --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------- |
| US-JOB-01 | As a candidate, I want to paste a job description into the platform, so that the system can understand what the role requires.                                     | P0       |
| US-JOB-02 | As a candidate, I want the system to extract required and preferred skills separately, so that I know which gaps are critical.                                     | P0       |
| US-JOB-03 | As a candidate, I want to save a job description for future reference, so that I can re-run analyses as I update my resume.                                        | P1       |
| US-JOB-04 | As a candidate, I want to see the structured requirement profile the system extracted from a JD, so that I can verify the extraction before trusting the analysis. | P1       |

---

## Resume Analysis & Evidence Matching

| ID          | Story                                                                                                                                                                                       | Priority |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| US-MATCH-01 | As a candidate, I want to see how each job requirement maps to my resume, so that I understand exactly where I am strong and where I am weak.                                               | P0       |
| US-MATCH-02 | As a candidate, I want each match to show me the source evidence from my resume, so that I can understand what the system found and where.                                                  | P0       |
| US-MATCH-03 | As a candidate, I want evidence strength indicators (strong / moderate / partial / missing) per skill, so that I get a nuanced view rather than a binary match.                             | P0       |
| US-MATCH-04 | As a candidate, I want the system to recognise implicit evidence (e.g. PostgreSQL as evidence for SQL), so that skills I have are not marked missing simply due to terminology differences. | P0       |

---

## Gap Analysis

| ID        | Story                                                                                                                                    | Priority |
| --------- | ---------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| US-GAP-01 | As a candidate, I want to see a clear list of missing requirements, so that I know exactly what gaps exist.                              | P0       |
| US-GAP-02 | As a candidate, I want each gap to include an explanation of why it is flagged, so that I understand the reasoning and can validate it.  | P0       |
| US-GAP-03 | As a candidate, I want gaps to be prioritised (critical vs. minor), so that I know what to address first.                                | P0       |
| US-GAP-04 | As a candidate, I want to see which gaps relate to required skills versus nice-to-have skills, so that I can triage my effort correctly. | P0       |

---

## Recommendations

| ID        | Story                                                                                                                                                                                              | Priority |
| --------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| US-REC-01 | As a candidate, I want a prioritised list of recommendations, so that I know exactly what to work on first.                                                                                        | P0       |
| US-REC-02 | As a candidate, I want each recommendation to explain what is missing and why it matters for this role, so that I can make an informed decision about whether to act on it.                        | P0       |
| US-REC-03 | As a candidate, I want recommendations that help me describe existing experience more clearly, so that I am improving representation rather than fabricating skills.                               | P0       |
| US-REC-04 | As a candidate, I want the system to be explicit when a skill is genuinely absent (not just poorly described), so that I am not misled into thinking a resume rewrite will solve a real skill gap. | P0       |

---

## Dashboard & History

| ID         | Story                                                                                                                                                 | Priority |
| ---------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| US-DASH-01 | As a candidate, I want to see an analysis dashboard summarising my alignment to a role, so that I can quickly assess fit.                             | P0       |
| US-DASH-02 | As a candidate, I want to view all my past analyses, so that I can track how my positioning has changed over time.                                    | P0       |
| US-DASH-03 | As a candidate, I want to compare two resume versions against the same job description, so that I can measure whether my edits improved my alignment. | P1       |
| US-DASH-04 | As a candidate, I want to drill into any skill or requirement for a detailed explanation, so that I understand the full picture beyond the summary.   | P0       |

---

## Background Processing & Feedback

| ID       | Story                                                                                                                                                 | Priority |
| -------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| US-BG-01 | As a candidate, I want to see a progress indicator while my resume is being analysed, so that I know the system is working and am not left wondering. | P0       |
| US-BG-02 | As a candidate, I want to be notified when my analysis is complete, so that I can navigate away and return when it is ready.                          | P1       |
| US-BG-03 | As a candidate, I want to see a clear error message if analysis fails, so that I know to retry or contact support.                                    | P0       |

---

## Privacy & Data Control

| ID         | Story                                                                                                                                                   | Priority |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| US-PRIV-01 | As a candidate, I want to see what data the system holds about me, so that I can make an informed decision about continuing to use the platform.        | P1       |
| US-PRIV-02 | As a candidate, I want to delete individual analyses without deleting my account, so that I have granular control over my data.                         | P1       |
| US-PRIV-03 | As a candidate, I want to know my resume content is not being used to train AI models without my consent, so that my professional data remains private. | P0       |
