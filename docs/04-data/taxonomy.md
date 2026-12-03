# Taxonomy

## Overview

The SiraMap taxonomy is the master reference data that enables skill normalisation, categorisation, and relationship mapping across the entire platform. It is the shared vocabulary that makes resumes and job descriptions comparable.

Without this taxonomy, two systems using different names for the same skill — `PostgreSQL` and `Postgres`, `ReactJS` and `React` — would fail to match.

---

## Taxonomy Structure

The taxonomy has three layers:

```
Layer 1: Canonical Skills
  └── Each skill has one canonical name
  └── All variants map to this name

Layer 2: Categories
  └── Each canonical skill belongs to one primary category
  └── Used for dashboard grouping and priority weighting

Layer 3: Relationships
  └── Edges between skills encoding implies / related / subset_of / requires
  └── Used by the matching engine to infer partial evidence
```

---

## Layer 1 — Canonical Skill Examples

### Programming Languages

| Canonical Name | Known Variants                           |
| -------------- | ---------------------------------------- |
| Python         | python, python3, Python3, py             |
| JavaScript     | JS, Javascript, ECMAScript, ES6, ES2015+ |
| TypeScript     | TS, Typescript                           |
| Go             | Golang, go-lang                          |
| Rust           | rust-lang                                |
| Java           | Java SE, Java EE, J2EE                   |
| C++            | cpp, C/C++, cplusplus                    |
| SQL            | Structured Query Language                |
| Bash           | Shell, sh, bash scripting                |

### Frontend Frameworks & Libraries

| Canonical Name | Known Variants                                       |
| -------------- | ---------------------------------------------------- |
| React          | ReactJS, React.js, React JS                          |
| Next.js        | NextJS, Next JS                                      |
| Vue.js         | Vue, VueJS, Vue JS                                   |
| Angular        | AngularJS (distinct — older, but commonly conflated) |
| Tailwind CSS   | Tailwind, TailwindCSS                                |
| shadcn/ui      | shadcn, shadcn-ui                                    |

### Backend Frameworks

| Canonical Name | Known Variants                                     |
| -------------- | -------------------------------------------------- |
| FastAPI        | fastapi                                            |
| Django         | Django REST Framework (DRF — related but distinct) |
| Flask          | flask                                              |
| Express.js     | Express, ExpressJS                                 |
| Spring Boot    | Spring, Spring Framework                           |
| Node.js        | NodeJS, Node JS, Node                              |

### Databases

| Canonical Name | Known Variants                                    |
| -------------- | ------------------------------------------------- |
| PostgreSQL     | Postgres, PSQL, pg, PostgreSQL Database           |
| MySQL          | mysql, MySQL Database                             |
| MongoDB        | Mongo, MongoDB Atlas                              |
| Redis          | redis cache                                       |
| Elasticsearch  | ES, Elastic                                       |
| SQLite         | sqlite3                                           |
| Supabase       | (product built on PostgreSQL; treated as related) |

### Cloud Platforms

| Canonical Name | Known Variants                      |
| -------------- | ----------------------------------- |
| AWS            | Amazon Web Services, Amazon AWS     |
| GCP            | Google Cloud, Google Cloud Platform |
| Azure          | Microsoft Azure, Azure Cloud        |
| Cloudflare     | CF                                  |

### DevOps & Infrastructure

| Canonical Name | Known Variants                                    |
| -------------- | ------------------------------------------------- |
| Docker         | docker containers, Docker Desktop                 |
| Kubernetes     | K8s, k8s                                          |
| Terraform      | terraform IaC                                     |
| GitHub Actions | GH Actions, GitHub CI                             |
| CI/CD          | Continuous Integration, Continuous Deployment     |
| Linux          | Unix, Ubuntu, Debian, CentOS (treated as related) |
| Nginx          | nginx                                             |

### ML / AI Frameworks

| Canonical Name | Known Variants                      |
| -------------- | ----------------------------------- |
| PyTorch        | pytorch, Torch                      |
| TensorFlow     | TF, TF2, tensorflow2                |
| Scikit-learn   | sklearn, scikit learn, Scikit Learn |
| Keras          | keras                               |
| Hugging Face   | HuggingFace, HF Transformers        |
| LangChain      | langchain                           |
| OpenAI API     | OpenAI, GPT API, ChatGPT API        |

### Data Engineering

| Canonical Name | Known Variants      |
| -------------- | ------------------- |
| Apache Spark   | Spark, PySpark      |
| Apache Airflow | Airflow             |
| dbt            | dbt Core, dbt Cloud |
| Apache Kafka   | Kafka               |
| Pandas         | pandas              |
| NumPy          | numpy               |

### Concepts & Methodologies

| Canonical Name              | Known Variants                       |
| --------------------------- | ------------------------------------ |
| REST APIs                   | REST, RESTful API, REST API, RESTful |
| GraphQL                     | graphql                              |
| Microservices               | microservice architecture            |
| Machine Learning            | ML, machine learning algorithms      |
| Deep Learning               | DL, neural networks (related)        |
| Natural Language Processing | NLP                                  |
| Computer Vision             | CV                                   |
| Agile                       | Agile methodology                    |
| Test-Driven Development     | TDD                                  |

---

## Layer 2 — Category Definitions

| Category ID        | Display Name            | Description                                 |
| ------------------ | ----------------------- | ------------------------------------------- |
| `language`         | Programming Languages   | Compiled and interpreted languages          |
| `framework`        | Frameworks & Libraries  | Application frameworks, UI libraries        |
| `database`         | Databases               | SQL, NoSQL, in-memory, search               |
| `cloud`            | Cloud Platforms         | Major cloud providers                       |
| `devops`           | DevOps & Infrastructure | Containers, orchestration, CI/CD            |
| `ml_framework`     | ML / AI Frameworks      | Training, inference, and AI SDK libraries   |
| `data_engineering` | Data Engineering        | Pipelines, transformation, batch processing |
| `nlp`              | NLP Tools               | Language processing libraries and models    |
| `concept`          | Concepts & Patterns     | Architecture patterns, design principles    |
| `methodology`      | Methodologies           | Development and delivery practices          |
| `domain`           | Domain Knowledge        | Industry or functional domain expertise     |
| `soft_skill`       | Soft Skills             | Interpersonal and leadership competencies   |

---

## Layer 3 — Skill Relationships

### Relationship Type Definitions

| Type        | Meaning                    | Matching Impact                           |
| ----------- | -------------------------- | ----------------------------------------- |
| `implies`   | A is direct evidence of B  | B matched as `partial` if A is `explicit` |
| `related`   | A is partial evidence of B | B matched at reduced confidence           |
| `requires`  | A requires B to be used    | A's presence implies basic B competency   |
| `subset_of` | A is a subset domain of B  | A contributes to B's evidence             |

### Relationship Examples

```
PostgreSQL  --[implies]-->      SQL
PostgreSQL  --[related]-->      Database Administration

FastAPI     --[requires]-->     Python
FastAPI     --[implies]-->      REST APIs
FastAPI     --[related]-->      API Development

Scikit-learn --[requires]-->    Python
Scikit-learn --[requires]-->    NumPy
Scikit-learn --[implies]-->     Machine Learning
Scikit-learn --[related]-->     Statistical Modelling

React       --[requires]-->     JavaScript
React       --[related]-->      TypeScript
React       --[related]-->      Frontend Development

Kubernetes  --[related]-->      Docker
Kubernetes  --[subset_of]-->    DevOps
Docker      --[subset_of]-->    DevOps

PyTorch     --[requires]-->     Python
PyTorch     --[related]-->      Deep Learning
PyTorch     --[related]-->      Machine Learning

PySpark     --[requires]-->     Python
PySpark     --[implies]-->      Apache Spark
PySpark     --[related]-->      Data Engineering

Next.js     --[requires]-->     React
Next.js     --[requires]-->     JavaScript
Next.js     --[related]-->      TypeScript
```

---

## Taxonomy Storage Format

The taxonomy is stored as JSON files under `data/taxonomy/` and loaded into the database on startup.

### `skills.json` (excerpt)

```json
[
  {
    "canonical_name": "PostgreSQL",
    "category": "database",
    "variants": ["Postgres", "PSQL", "pg", "PostgreSQL Database"],
    "aliases_regex": "postgres(ql)?|psql|\\bpg\\b"
  }
]
```

### `relationships.json` (excerpt)

```json
[
  {
    "from": "PostgreSQL",
    "to": "SQL",
    "type": "implies",
    "weight": 0.85
  },
  {
    "from": "FastAPI",
    "to": "Python",
    "type": "requires",
    "weight": 1.0
  }
]
```

---

## Taxonomy Governance

The taxonomy is not static. It grows as the system encounters new skills in real data.

| Process                    | How                                                       |
| -------------------------- | --------------------------------------------------------- |
| New variants discovered    | Logged automatically during parsing; reviewed weekly      |
| New canonical skills added | Engineering review + category assignment required         |
| New relationships added    | Must be validated against matching benchmark before merge |
| Deprecation of a canonical | Rename with migration; old analyses preserved             |

Taxonomy version is tracked. Analyses record the taxonomy version at time of creation so that result changes can be attributed to taxonomy updates vs pipeline changes.

---

## Related Documents

- [`../03-ai-intelligence/skill-intelligence.md`](../03-ai-intelligence/skill-intelligence.md) — how the taxonomy is used in normalisation
- [`../03-ai-intelligence/matching-engine.md`](../03-ai-intelligence/matching-engine.md) — how relationships feed into matching
- [`../07-evaluation/test-datasets.md`](../07-evaluation/test-datasets.md) — evaluation uses taxonomy to validate extraction accuracy
