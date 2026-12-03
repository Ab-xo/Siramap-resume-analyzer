# Functional Requirements

## Overview

This document defines what the system must do. Each requirement is tagged with a unique ID, a priority (P0 = MVP critical, P1 = MVP important, P2 = post-MVP), and the module it belongs to.

---

## Module: Authentication & User Management

| ID      | Requirement                                                        | Priority |
| ------- | ------------------------------------------------------------------ | -------- |
| AUTH-01 | Users must be able to register with an email address and password  | P0       |
| AUTH-02 | Users must be able to log in with valid credentials                | P0       |
| AUTH-03 | Passwords must be hashed; plaintext passwords must never be stored | P0       |
| AUTH-04 | Sessions must expire after a configurable idle period              | P0       |
| AUTH-05 | Users must be able to request a password reset via email           | P1       |
| AUTH-06 | Users must be able to delete their account and all associated data | P0       |
| AUTH-07 | OAuth login (Google)                                               | P2       |

---

## Module: Resume Management

| ID     | Requirement                                                                 | Priority |
| ------ | --------------------------------------------------------------------------- | -------- |
| RES-01 | Users must be able to upload a resume in PDF format                         | P0       |
| RES-02 | Users must be able to upload a resume in DOCX format                        | P0       |
| RES-03 | Users must be able to paste resume text directly                            | P0       |
| RES-04 | Uploaded files must be validated for file type and size (max 10 MB)         | P0       |
| RES-05 | Files must be stored in object storage, not directly in the database        | P0       |
| RES-06 | Users must be able to view a list of their uploaded resumes                 | P0       |
| RES-07 | Users must be able to delete individual resume files                        | P0       |
| RES-08 | The system must support multiple resume versions per user                   | P1       |
| RES-09 | Each resume version must be linked to a version number and upload timestamp | P1       |

---

## Module: Resume Parsing & Candidate Profile

| ID       | Requirement                                                                                   | Priority |
| -------- | --------------------------------------------------------------------------------------------- | -------- |
| PARSE-01 | The system must extract the candidate's name and contact information                          | P0       |
| PARSE-02 | The system must extract education history (institution, degree, field, dates)                 | P0       |
| PARSE-03 | The system must extract work experience (company, role, dates, responsibilities)              | P0       |
| PARSE-04 | The system must extract projects (name, description, technologies used)                       | P0       |
| PARSE-05 | The system must extract listed skills                                                         | P0       |
| PARSE-06 | The system must extract certifications and achievements                                       | P1       |
| PARSE-07 | The system must normalise extracted skills to canonical forms                                 | P0       |
| PARSE-08 | The system must classify evidence strength per skill: explicit / implicit / weak / none       | P0       |
| PARSE-09 | Parsing must be performed asynchronously; the user must not wait synchronously for the result | P0       |
| PARSE-10 | The system must handle malformed or partially structured resumes without crashing             | P0       |
| PARSE-11 | Parsing results must be stored as structured JSON linked to the resume version                | P0       |

---

## Module: Job Description Analysis

| ID     | Requirement                                                          | Priority |
| ------ | -------------------------------------------------------------------- | -------- |
| JOB-01 | Users must be able to paste a job description as plain text          | P0       |
| JOB-02 | Users must be able to upload a job description file (PDF, DOCX, TXT) | P1       |
| JOB-03 | The system must extract the role title and seniority level           | P0       |
| JOB-04 | The system must extract required skills                              | P0       |
| JOB-05 | The system must extract preferred / nice-to-have skills              | P0       |
| JOB-06 | The system must extract responsibilities and key activities          | P0       |
| JOB-07 | The system must extract education and experience requirements        | P0       |
| JOB-08 | The system must extract domain knowledge requirements                | P1       |
| JOB-09 | Job requirement profiles must be stored and linked to analyses       | P0       |
| JOB-10 | The system must distinguish required from preferred requirements     | P0       |

---

## Module: Evidence Matching

| ID       | Requirement                                                                   | Priority |
| -------- | ----------------------------------------------------------------------------- | -------- |
| MATCH-01 | The system must match each job requirement against the candidate profile      | P0       |
| MATCH-02 | Each match must be assigned one of: Strong / Moderate / Partial / Missing     | P0       |
| MATCH-03 | Each match must identify the source of evidence (section + text excerpt)      | P0       |
| MATCH-04 | Matching must use a hybrid approach: lexical + semantic + structural signals  | P0       |
| MATCH-05 | Skill relationships must be used in matching (e.g. PostgreSQL → SQL evidence) | P0       |
| MATCH-06 | Matching results must be stored per analysis for retrieval                    | P0       |
| MATCH-07 | Matching must not hallucinate evidence that is not present in the resume      | P0       |

---

## Module: Gap Analysis

| ID     | Requirement                                                                                  | Priority |
| ------ | -------------------------------------------------------------------------------------------- | -------- |
| GAP-01 | The system must produce a list of missing requirements (no evidence found)                   | P0       |
| GAP-02 | The system must produce a list of partial requirements (weak or ambiguous evidence)          | P0       |
| GAP-03 | Each gap must include an explanation referencing the specific requirement and evidence state | P0       |
| GAP-04 | Gaps must be prioritised: required gaps ranked above preferred gaps                          | P0       |
| GAP-05 | Gap analysis output must be stored and retrievable per analysis                              | P0       |

---

## Module: Recommendation Engine

| ID     | Requirement                                                                          | Priority |
| ------ | ------------------------------------------------------------------------------------ | -------- |
| REC-01 | The system must generate a prioritised list of recommendations (HIGH / MEDIUM / LOW) | P0       |
| REC-02 | Each recommendation must link to a specific gap                                      | P0       |
| REC-03 | Recommendations must improve representation of existing skills only                  | P0       |
| REC-04 | When a skill is genuinely absent, the recommendation must state this honestly        | P0       |
| REC-05 | Recommendations must not suggest adding skills the candidate cannot evidence         | P0       |
| REC-06 | Recommendations must be stored and retrievable per analysis                          | P0       |

---

## Module: Analysis Dashboard

| ID      | Requirement                                                                            | Priority |
| ------- | -------------------------------------------------------------------------------------- | -------- |
| DASH-01 | The dashboard must display an overall alignment summary (not a single ATS-style score) | P0       |
| DASH-02 | The dashboard must display per-requirement evidence status                             | P0       |
| DASH-03 | Users must be able to drill into any requirement to see its explanation                | P0       |
| DASH-04 | The dashboard must display the prioritised recommendations panel                       | P0       |
| DASH-05 | Users must be able to view past analyses                                               | P0       |
| DASH-06 | Version comparison view (v1 vs v2 alignment delta)                                     | P1       |

---

## Module: Background Processing

| ID    | Requirement                                                  | Priority |
| ----- | ------------------------------------------------------------ | -------- |
| BG-01 | Resume parsing must run as an asynchronous background job    | P0       |
| BG-02 | Analysis pipeline must run as an asynchronous background job | P0       |
| BG-03 | The frontend must poll or subscribe to job status            | P0       |
| BG-04 | Failed jobs must be retried up to a configurable maximum     | P0       |
| BG-05 | Failed jobs must be logged with error detail                 | P0       |
