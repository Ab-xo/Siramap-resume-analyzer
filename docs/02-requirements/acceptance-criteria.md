# Acceptance Criteria

## Overview

Acceptance criteria define the specific, testable conditions that must be true for a feature to be considered complete. Each criterion is written in Given / When / Then format and maps to a user story or functional requirement.

---

## Authentication

### AC-AUTH-01 — Registration

**Given** a user visits the registration page  
**When** they enter a valid email and a password of at least 8 characters and submit  
**Then** an account is created, the password is stored as a hash (never plaintext), and the user is redirected to the dashboard

**Given** a user attempts to register with an email that already exists  
**When** they submit the form  
**Then** the system returns a clear error message: "An account with this email already exists"

---

### AC-AUTH-02 — Login

**Given** a registered user enters their correct credentials  
**When** they submit the login form  
**Then** they receive a valid session token and are redirected to their dashboard

**Given** a user enters an incorrect password  
**When** they submit the form  
**Then** the system returns a generic error ("Invalid credentials") without revealing whether the email exists

---

### AC-AUTH-04 — Account Deletion

**Given** a logged-in user requests full account deletion  
**When** they confirm the deletion  
**Then** all resume files are removed from object storage, all analysis records are deleted from the database, the user account and PII are deleted, and a confirmation email is sent within 60 seconds

---

## Resume Management

### AC-RES-01 — PDF Upload

**Given** a logged-in user uploads a valid PDF resume under 10 MB  
**When** the upload completes  
**Then** the file is stored in object storage, a database record is created with the file reference and timestamp, and a parsing job is queued

**Given** a user uploads a file larger than 10 MB  
**When** the upload is attempted  
**Then** the system rejects the file before it is stored and returns an error message indicating the size limit

**Given** a user uploads a file with a disallowed extension (e.g. `.exe`)  
**When** the upload is attempted  
**Then** the system rejects the file and returns an error message indicating the allowed formats

---

## Resume Parsing

### AC-PARSE-01 — Structured Extraction

**Given** a valid PDF resume is uploaded  
**When** the parsing job completes  
**Then** the extracted output is a valid JSON object containing at minimum: name, education (array), experience (array), skills (array), projects (array)

**Given** a resume with no skills section  
**When** parsing completes  
**Then** the skills array is empty (not null) and no error is raised

**Given** a malformed or near-empty PDF  
**When** parsing is attempted  
**Then** the job fails gracefully, is marked with status `failed`, an error is logged, and the user is informed that parsing could not be completed

---

### AC-PARSE-07 — Skill Normalisation

**Given** a resume containing the text "PostgreSQL", "Postgres", and "PSQL"  
**When** parsing completes  
**Then** all three are normalised to a single canonical skill entry: `PostgreSQL`

**Given** a resume containing "ReactJS", "React.js", and "React"  
**When** parsing completes  
**Then** all three are normalised to `React`

---

## Job Description Analysis

### AC-JOB-01 — JD Parsing

**Given** a user pastes a job description and submits  
**When** parsing completes  
**Then** the system extracts at minimum: role title, a list of required skills, and a list of preferred skills

**Given** a job description that does not clearly separate required from preferred skills  
**When** parsing completes  
**Then** the system classifies skills by confidence and marks ambiguous cases appropriately rather than failing

---

## Evidence Matching

### AC-MATCH-02 — Match Classification

**Given** a candidate has "Python" explicitly listed in their skills section  
**When** the job requires Python  
**Then** the match is classified as `Strong`

**Given** a candidate has "PostgreSQL" in their skills and the job requires "SQL"  
**When** matching runs  
**Then** the SQL requirement is classified as at least `Partial` (not `Missing`) due to the skill relationship

**Given** a job requires "Docker" and the resume contains no mention of Docker, containerisation, or any related tool  
**When** matching runs  
**Then** the Docker requirement is classified as `Missing`

---

### AC-MATCH-07 — No Hallucination

**Given** a job requires AWS and the resume contains no mention of AWS, cloud infrastructure, or any related service  
**When** the system generates the analysis  
**Then** the evidence source for AWS must be empty and the status must be `Missing` — the system must not fabricate evidence

---

## Gap Analysis

### AC-GAP-01 — Missing Requirements List

**Given** an analysis where 3 required skills have no evidence  
**When** the gap analysis completes  
**Then** all 3 appear in the missing requirements list with explanations

### AC-GAP-04 — Priority Ordering

**Given** a gap analysis with both required and preferred skill gaps  
**When** the results are displayed  
**Then** required skill gaps appear above preferred skill gaps in the prioritised list

---

## Recommendations

### AC-REC-03 — Evidence-Based Recommendations

**Given** a candidate has Python experience in their projects but has not explicitly listed Python under skills  
**When** a recommendation is generated  
**Then** the recommendation says "Add Python explicitly to your skills section — evidence exists in your project descriptions" rather than treating it as a genuine skill gap

### AC-REC-05 — Honesty Constraint

**Given** a candidate has no Docker experience anywhere in their resume  
**When** a recommendation is generated for the Docker gap  
**Then** the recommendation explicitly states: "Docker is required but no evidence was found. Only add this if you genuinely have this experience."

---

## Dashboard

### AC-DASH-01 — Alignment Summary

**Given** an analysis is complete  
**When** the user views the dashboard  
**Then** they see a per-category alignment breakdown (Technical Skills, Experience, Projects, Education) — not a single overall percentage

### AC-DASH-03 — Version Comparison

**Given** a user has analysed resume v1 and v2 against the same job  
**When** they open the comparison view  
**Then** they see a diff showing which requirements improved, which worsened, and which are unchanged, with before/after evidence status

---

## Background Processing

### AC-BG-01 — Async Status

**Given** a user submits an analysis  
**When** the job is queued  
**Then** the frontend shows a progress indicator within 2 seconds of submission

**Given** an analysis job fails after 3 retry attempts  
**When** the final attempt fails  
**Then** the job is marked `failed`, the error is logged, and the user sees: "Analysis could not be completed. Please try again or contact support."

---

## Data Deletion (Privacy)

### AC-PRIV-01 — Full Data Deletion

**Given** a user deletes their account  
**When** the deletion is processed  
**Then** within 24 hours: all resume files are purged from object storage, all rows in resumes, analyses, profiles, and recommendations tables are deleted, and the user row is deleted

**Given** a user deletes a single resume file  
**When** the deletion is confirmed  
**Then** the file is removed from object storage and the database record is soft-deleted immediately, with hard deletion within 24 hours
