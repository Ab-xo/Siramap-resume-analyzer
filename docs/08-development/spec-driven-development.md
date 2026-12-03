# Spec-Driven Development

## Purpose

SiraMap has a detailed product concept and broad requirements, but its current code is an early TypeScript monorepo scaffold. Feature work needs a small, testable contract that connects the product problem to code, data handling, and verification without treating proposed architecture as already implemented.

This document defines that contract. For each feature, agree on its specification before implementation; implement only what the specification requires; and use its acceptance criteria to verify completion.

## Is data needed before development?

**Not for repository setup, documentation structure, or a basic API/web scaffold.** Do not block those activities waiting for production data.

**Yes, data requirements must be specified before implementing any feature that accepts, extracts, stores, transforms, shares, or deletes user or evaluation data.** The spec must state:

- Which inputs and outputs the feature handles, including field names, types, and representative examples.
- Whether data is user-provided, derived, operational, or evaluation-only.
- Whether it contains personal or sensitive information.
- Where it is stored or sent, who can access it, and how long it is retained.
- How it is validated, redacted from logs, reprocessed, and deleted.
- What happens when input is missing, malformed, incomplete, or ambiguous.

Use **synthetic, clearly labelled fixtures** for development and evaluation unless a reviewed dataset has been explicitly approved. Do not commit real resumes, job-seeker contact details, credentials, or unredacted production data. A data model is not a reason to collect data early: persist only what the feature needs.

For SiraMap's first product slice, the domain contract should distinguish raw resume content, extracted candidate evidence, job requirements, match results, and recommendations. Matching and recommendations must retain traceable evidence references; absent evidence must remain absent rather than being inferred or invented.

## Source of truth

Use the existing documents for product-wide intent and create a focused feature specification for each implementation slice:

1. [Problem statement](../01-product/problem-statement.md) and [product overview](../01-product/product-overview.md) define why the product exists and the outcome it should provide.
2. [Product scope](../01-product/product-scope.md) defines MVP boundaries.
3. [Functional requirements](../02-requirements/functional-requirements.md), [acceptance criteria](../02-requirements/acceptance-criteria.md), and applicable security, data, and AI documents define cross-feature obligations.
4. The feature spec defines the concrete behavior, data contract, and tests for one deliverable.
5. The code and automated checks implement and verify that approved contract.

If these sources conflict, do not silently choose one. Record the conflict in the feature spec and resolve it before implementation, updating the higher-level source where necessary. Code is evidence of current behavior, not proof that conflicting behavior was intended.

## Repository organization

Keep product-wide documentation in `docs/`. Store implementation-ready feature specifications in a top-level `specs/` directory, grouped by domain and feature:

```text
specs/
├── README.md
├── auth/
│   └── account-registration/
│       └── spec.md
├── resumes/
│   └── resume-ingestion/
│       └── spec.md
├── jobs/
│   └── job-requirement-extraction/
│       └── spec.md
└── analysis/
    └── evidence-matching/
        └── spec.md
```

Create a feature folder when work is approved; do not pre-create empty folders for every roadmap item. Keep diagrams and any non-text fixtures beside the spec only when they are specific to that feature. Shared evaluation data belongs under the established `data/evaluation/` area and must follow the data handling rules above.

Map implementation to the repository's existing monorepo rather than copying the aspirational architecture into new directories:

```text
apps/api/                 # HTTP API and application services
apps/web/                 # Web experience
services/ai/              # AI-specific capabilities
services/workers/         # Asynchronous processing
packages/types/           # Shared TypeScript contracts
packages/validation/      # Shared input/output validation
packages/database/        # Persistence and migrations
tests/                    # Cross-package/integration tests
specs/                    # Approved feature contracts
```

These are current repository locations, not a requirement to put every feature in every package. A feature spec names only the paths and boundaries it actually changes.

## Feature specification template

Copy this template into `specs/<domain>/<feature>/spec.md`. Remove sections that do not apply and explain why; do not fill gaps with invented behavior.

```markdown
# <Feature name>

- Status: Draft | Approved | Implemented | Superseded
- Owner: <team or person>
- Last updated: YYYY-MM-DD
- Product references: <links to product/requirements docs and requirement IDs>

## Problem and outcome
Who has the problem? What observable outcome does this feature provide?

## Scope
### In scope
- ...
### Out of scope
- ...

## User flow and behavior
Describe the normal flow, user-visible states, and important alternatives.

## Requirements
- <SPEC-001> The system shall ...

## Data contract and privacy
| Data | Source | Shape / validation | Sensitivity | Storage / recipient | Retention / deletion |
| --- | --- | --- | --- | --- | --- |
| ... | ... | ... | ... | ... | ... |

State whether fixtures are synthetic. Identify fields that must never appear
in logs, analytics, prompts, or error responses.

## Interfaces
Document the relevant API, UI, event, and package contracts. Include request
and response examples, error shapes, and authorization rules where applicable.

## Acceptance criteria
### <AC-001 — concise name>
**Given** ...
**When** ...
**Then** ...

Include negative, boundary, and failure cases, not only the happy path.

## Quality and safety constraints
Specify relevant performance, accessibility, security, privacy, reliability,
AI grounding, and evaluation thresholds. Cite shared policy documents.

## Implementation boundaries
List expected packages/files and migrations, if known. Record dependencies
and decisions; do not prescribe speculative structure.

## Verification
| Criterion / requirement | Verification | Expected result |
| --- | --- | --- |
| AC-001 | Automated test / manual check | ... |

List the exact commands for relevant lint, type-check, build, unit,
integration, and (where applicable) AI evaluation checks.

## Open questions and decisions
- [ ] Question — owner — decision needed by

## Delivery checklist
- [ ] Spec approved and linked to product requirements
- [ ] Acceptance criteria cover failure and privacy cases
- [ ] Implementation and tests trace to requirement/criterion IDs
- [ ] Relevant quality checks pass
- [ ] Documentation and data handling notes are updated
```

## Workflow

### 1. Select one vertical slice

Choose the smallest user-observable outcome that advances the [MVP scope](../01-product/product-scope.md). A slice should cross only the layers needed to deliver and verify that outcome. Avoid starting with infrastructure or AI complexity that does not serve a specified user flow.

### 2. Reconcile current state and decisions

Read relevant product, requirements, data, security, AI, and architecture docs; inspect the affected package manifests and code. Mark proposals as proposals. Resolve decisions that change implementation boundaries before approving the spec.

**Current decision gate: technology stack.** The checked-in workspace uses TypeScript/Express and Vite, while parts of the product concept and roadmap assume FastAPI, Next.js, Python, and Celery. The team must either confirm the existing TypeScript direction or approve and document a migration before feature specs depend on a Python/Next.js architecture. Do not mix both stacks by assumption.

### 3. Write and review the spec

Define the user outcome, scope, requirements, data behavior, interfaces, failure behavior, and measurable acceptance criteria. Review it against existing requirement IDs and the honesty, evidence-first, and data-minimisation principles. Resolve blocking open questions. Mark the spec `Approved` only when an engineer can implement and verify it without guessing at product behavior.

### 4. Derive implementation tasks

Break the approved spec into small tasks. Each task references one or more requirement or acceptance-criterion IDs and names the affected package or boundary. Keep this mapping in the pull request or issue; do not create tasks that expand scope without updating and re-approving the spec.

### 5. Implement and verify

Implement the smallest complete path. Add tests at the boundary where each behavior is observable. For data and AI features, test malformed input, missing evidence, permission boundaries, deletion/logging expectations, and failure behavior as applicable. Run the package-level checks covering changed code; run evaluation against an approved synthetic or otherwise reviewed dataset when extraction, matching, prompts, or recommendations change.

### 6. Close the loop

Before marking work complete, verify every acceptance criterion, update directly related docs and schemas, and confirm no real PII or secrets entered source control. If implementation needs a behavior change, revise the spec and its acceptance criteria in the same change; do not let code silently redefine the contract.

## Readiness and completion gates

A feature is **ready to implement** only when:

- Its user problem and intended outcome are clear.
- Scope and out-of-scope behavior are explicit.
- Data and privacy impact is documented or explicitly marked not applicable.
- Interfaces and failure behavior are specified where applicable.
- Acceptance criteria can be tested objectively.
- Required architecture and technology decisions are resolved.

A feature is **done** only when:

- Every approved acceptance criterion is verified.
- Relevant tests, lint, type-check, and build checks pass.
- AI-related changes meet their specified evaluation and grounding checks.
- Related docs, data contracts, and migrations are consistent.
- The final change introduces no unapproved scope, secrets, or real personal data.

## Relationship to other development docs

- [Development workflow](./development-workflow.md) covers day-to-day collaboration and pull request habits.
- [Roadmap](./roadmap.md) defines broad phases; it is not a substitute for feature acceptance criteria.
- [Milestones](./milestones.md) define phase checkpoints; implement them through approved feature specs.
- [Data strategy](../04-data/data-strategy.md) and [security](../06-security/security.md) define shared data and protection principles.
