# SiraMap documentation

This folder is organized by product and engineering concern. Start with the product definition, then follow the requirements and design documents as the system is implemented.

## Start here

1. [Problem statement](./01-product/problem-statement.md) — the user problem and why keyword-only scoring falls short.
2. [Product overview](./01-product/product-overview.md) — vision, product thesis, and MVP.
3. [Product scope](./01-product/product-scope.md) — included and excluded work.
4. [Functional requirements](./02-requirements/functional-requirements.md) — capabilities the MVP must provide.
5. [System architecture](./05-architecture/system-architecture.md) — proposed system design; see its status note before treating it as current implementation.
6. [Spec-driven development](./08-development/spec-driven-development.md) — how to turn product intent into approved, testable feature contracts.
7. [Roadmap](./08-development/roadmap.md) — planned delivery stages.

## Folder guide

| Folder | Purpose | Start with |
| --- | --- | --- |
| [`01-product`](./01-product/) | Defines the problem, users, product value, scope, and journeys | [Product overview](./01-product/product-overview.md) |
| [`02-requirements`](./02-requirements/) | States functional and non-functional requirements and how to verify them | [Functional requirements](./02-requirements/functional-requirements.md) |
| [`03-ai-intelligence`](./03-ai-intelligence/) | Describes the AI pipeline and its extraction, matching, and recommendation components | [AI system overview](./03-ai-intelligence/ai-system-overview.md) |
| [`04-data`](./04-data/) | Defines data strategy, candidate/job models, schemas, and taxonomy | [Data model](./04-data/data-model.md) |
| [`05-architecture`](./05-architecture/) | Documents application, database, AI pipeline, and deployment architecture | [System architecture](./05-architecture/system-architecture.md) |
| [`06-security`](./06-security/) | Covers security, privacy, personal data handling, and AI safety | [Security](./06-security/security.md) |
| [`07-evaluation`](./07-evaluation/) | Defines quality metrics, evaluation strategy, and test data | [Evaluation strategy](./07-evaluation/evaluation-strategy.md) |
| [`08-development`](./08-development/) | Guides setup, spec-driven implementation, workflow, milestones, roadmap, and deployment | [Spec-driven development](./08-development/spec-driven-development.md) |

## Diagrams and images

Rendered diagrams and their editable source files live in [`../diagrams/`](../diagrams/). The professional SVG set includes:

| Diagram | What it shows |
| --- | --- |
| [System context](../diagrams/professional/01-system-context.svg) | SiraMap and its users and external dependencies |
| [Container architecture](../diagrams/professional/02-container-diagram.svg) | Major application containers and their connections |
| [AI pipeline](../diagrams/professional/03-ai-pipeline.svg) | From resume/job input through evidence matching and recommendations |
| [Request flow](../diagrams/professional/04-request-flow.svg) | Runtime request and analysis sequence |
| [Data model](../diagrams/professional/05-data-model.svg) | Main entities and their relationships |
| [Deployment](../diagrams/professional/06-deployment.svg) | Proposed deployment components |

These diagrams complement the written specifications. Where a diagram or architecture proposal differs from the current code, use the code and package manifests to determine what is implemented and record the architecture decision before implementation.
