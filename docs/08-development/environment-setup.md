# Environment Setup

> Complete local development environment setup for SiraMap on Windows.
> Follow every section in order. Do not skip verification steps.

---

## What You Will Install

| Category | Tool | Version | Purpose |
|---|---|---|---|
| Version control | Git | Latest | Source control |
| Runtime — Frontend | Node.js | 20 LTS | Next.js development server |
| Package manager — Frontend | pnpm | 9+ | Node package management |
| Runtime — Backend | Python | 3.12 | FastAPI + AI pipeline |
| Package manager — Backend | pip + pyenv | Latest | Python version management |
| Containerisation | Docker Desktop | Latest | Runs all services locally |
| Code editor | VS Code | Latest | Primary editor |
| API testing | Bruno | Latest | REST API client |
| Database GUI | DBeaver | Latest | PostgreSQL inspection |
| Secret generation | OpenSSL (via Git) | — | JWT secret generation |

---

## Section 1 — Git

### Install

Download from [git-scm.com/download/win](https://git-scm.com/download/win)

During installation, choose:
- **Default editor:** Visual Studio Code (or your preference)
- **Initial branch name:** `main`
- **Line ending:** `Checkout Windows-style, commit Unix-style` (CRLF → LF)
- **Terminal:** Use Git Bash (also installs OpenSSL — needed later)

### Verify

```powershell
git --version
# git version 2.45.x or higher
```

### Configure

```powershell
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --global core.autocrlf input
git config --global init.defaultBranch main
```

---

## Section 2 — Node.js

SiraMap's frontend runs on Next.js 15. Node.js 20 LTS is required.

### Install via fnm (recommended — allows switching versions)

```powershell
# Install fnm (Fast Node Manager)
winget install Schniz.fnm

# Restart PowerShell, then:
fnm install 20
fnm use 20
fnm default 20
```

**Alternative:** Download the installer directly from [nodejs.org](https://nodejs.org/en/download) — choose **20 LTS**.

### Verify

```powershell
node --version
# v20.x.x

npm --version
# 10.x.x
```

---

## Section 3 — pnpm

pnpm is faster and more disk-efficient than npm. It is the required package manager for the frontend.

### Install

```powershell
# Enable corepack (ships with Node.js 20)
corepack enable
corepack prepare pnpm@latest --activate
```

### Verify

```powershell
pnpm --version
# 9.x.x or higher
```

---

## Section 4 — Python 3.12

SiraMap's backend (FastAPI, AI pipeline, Celery workers) requires Python 3.12.

### Install via pyenv-win (recommended — allows switching versions)

```powershell
# Install pyenv-win
Invoke-WebRequest -UseBasicParsing -Uri "https://raw.githubusercontent.com/pyenv-win/pyenv-win/master/pyenv-win/install-pyenv-win.ps1" -OutFile "./install-pyenv-win.ps1"
.\install-pyenv-win.ps1
```

Restart PowerShell, then:

```powershell
pyenv install 3.12.4
pyenv global 3.12.4
```

**Alternative:** Download the installer from [python.org/downloads](https://www.python.org/downloads/) — choose **Python 3.12.x**. During install, check **"Add Python to PATH"**.

### Verify

```powershell
python --version
# Python 3.12.x

pip --version
# pip 24.x.x
```

### Install uv (fast Python package manager — replaces pip for the project)

```powershell
pip install uv
```

```powershell
uv --version
# uv 0.4.x or higher
```

> `uv` installs Python packages significantly faster than pip and handles virtual environments cleanly. All backend dependency commands in this project use it.

---

## Section 5 — Docker Desktop

All infrastructure services (PostgreSQL, Redis, MinIO) run inside Docker. You never install them directly.

### Install

Download from [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/)

During installation:
- Enable **WSL 2 backend** (required on Windows — Docker will prompt)
- Enable **"Start Docker Desktop when you log in"** (optional but convenient)

After installation, open Docker Desktop and wait for the engine to start (green icon in the taskbar).

### Install WSL 2 (if not already present)

```powershell
# Run as Administrator
wsl --install
# Restart your machine after this completes
```

### Verify

```powershell
docker --version
# Docker version 26.x.x

docker compose version
# Docker Compose version v2.x.x

docker run hello-world
# Should print: "Hello from Docker!"
```

> If `docker run hello-world` fails, Docker Desktop is not running. Check the system tray.

---

## Section 6 — VS Code

### Install

Download from [code.visualstudio.com](https://code.visualstudio.com/)

### Required Extensions

Install these from the Extensions panel (`Ctrl+Shift+X`) or via the commands below:

```powershell
# Python development
code --install-extension ms-python.python
code --install-extension ms-python.mypy-type-checker
code --install-extension charliermarsh.ruff

# TypeScript / Next.js
code --install-extension dbaeumer.vscode-eslint
code --install-extension esbenp.prettier-vscode
code --install-extension bradlc.vscode-tailwindcss

# Docker + containers
code --install-extension ms-azuretools.vscode-docker

# Database
code --install-extension mtxr.sqltools
code --install-extension mtxr.sqltools-driver-pg

# General productivity
code --install-extension eamodio.gitlens
code --install-extension usernamehw.errorlens
code --install-extension streetsidesoftware.code-spell-checker
```

### Recommended Workspace Settings

Create `.vscode/settings.json` in the project root:

```json
{
  "editor.formatOnSave": true,
  "editor.defaultFormatter": "esbenp.prettier-vscode",
  "[python]": {
    "editor.defaultFormatter": "charliermarsh.ruff",
    "editor.codeActionsOnSave": {
      "source.fixAll.ruff": "explicit",
      "source.organizeImports.ruff": "explicit"
    }
  },
  "python.defaultInterpreterPath": "${workspaceFolder}/apps/api/.venv/bin/python",
  "mypy-type-checker.importStrategy": "fromEnvironment",
  "tailwindCSS.experimental.classRegex": [
    ["cva\\(([^)]*)\\)", "[\"'`]([^\"'`]*).*?[\"'`]"]
  ]
}
```

---

## Section 7 — Bruno (API Testing)

Bruno is a fast, offline-first REST client. It replaces Postman for this project.

### Install

Download from [usebruno.com](https://www.usebruno.com/)

> After the project API is running, a Bruno collection will live at `apps/api/bruno/` with pre-built requests for every endpoint.

---

## Section 8 — DBeaver (Database GUI)

DBeaver connects directly to the local PostgreSQL container for inspecting tables, running queries, and verifying migrations.

### Install

Download the **Community Edition** from [dbeaver.io/download](https://dbeaver.io/download/)

### Connection settings (use after Docker is running)

| Field | Value |
|---|---|
| Host | `localhost` |
| Port | `5432` |
| Database | `siramap` |
| Username | `siramap` |
| Password | *(value from your `.env` file — `POSTGRES_PASSWORD`)* |

---

## Section 9 — OpenAI API Key

You need an OpenAI account with API access. The project uses `gpt-4o-mini` and `text-embedding-3-small`.

### Get your key

1. Go to [platform.openai.com/api-keys](https://platform.openai.com/api-keys)
2. Create a new key — name it `siramap-dev`
3. Copy it immediately (you cannot view it again)

### Estimated cost

Running the full pipeline during development costs approximately **$0.009 per analysis**. A realistic development session with 20–30 test analyses costs less than $0.50.

> Set a **usage limit** in the OpenAI dashboard under Billing → Usage limits. $5/month is more than enough for development.

---

## Section 10 — Clone and Configure the Project

```powershell
# 1. Clone
git clone https://github.com/your-org/siramap.git
cd siramap

# 2. Copy environment template
copy .env.example .env
```

### Fill in your `.env` file

Open `.env` in VS Code and set these values:

```bash
# ── REQUIRED — fill these in ──────────────────────

POSTGRES_PASSWORD=choose_a_strong_local_password
MINIO_ROOT_USER=siramap_local
MINIO_ROOT_PASSWORD=choose_a_strong_minio_password

OPENAI_API_KEY=sk-...your-key-here...

# Generate a JWT secret (run this in Git Bash):
# openssl rand -hex 64
JWT_SECRET=paste_64_char_hex_string_here

# ── LEAVE THESE AS-IS for local development ───────

DATABASE_URL=postgresql+asyncpg://siramap:${POSTGRES_PASSWORD}@postgres:5432/siramap
REDIS_URL=redis://redis:6379/0
OBJECT_STORAGE_ENDPOINT=http://minio:9000
OBJECT_STORAGE_BUCKET=siramap-resumes
OBJECT_STORAGE_ACCESS_KEY=${MINIO_ROOT_USER}
OBJECT_STORAGE_SECRET_KEY=${MINIO_ROOT_PASSWORD}
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=15
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7
ENVIRONMENT=development
LOG_LEVEL=debug
MAX_UPLOAD_SIZE_MB=10
```

### Generate the JWT secret

```bash
# Run in Git Bash (not PowerShell)
openssl rand -hex 64
```

Paste the output as the value of `JWT_SECRET`.

---

## Section 11 — First Boot

```powershell
# Start all services (builds images on first run — takes 3–5 minutes)
docker compose up --build

# In a separate terminal — run database migrations
docker compose exec api alembic upgrade head

# Verify all services are healthy
docker compose ps
```

Expected output from `docker compose ps`:

```
NAME                STATUS          PORTS
siramap-frontend    running         0.0.0.0:3000->3000/tcp
siramap-api         running         0.0.0.0:8000->8000/tcp
siramap-worker      running
siramap-postgres    running         0.0.0.0:5432->5432/tcp
siramap-redis       running         0.0.0.0:6379->6379/tcp
siramap-minio       running         0.0.0.0:9000->9000/tcp
                                    0.0.0.0:9001->9001/tcp
```

### Verify each service

```powershell
# API health check
curl http://localhost:8000/health
# Expected: {"status": "ok"}

# API interactive docs
start http://localhost:8000/docs

# Frontend
start http://localhost:3000

# MinIO console (object storage admin)
start http://localhost:9001
# Login: MINIO_ROOT_USER / MINIO_ROOT_PASSWORD from .env
```

---

## Section 12 — Install Local Python Dependencies (for IDE support)

Even though the backend runs inside Docker, installing Python deps locally gives VS Code type checking, autocomplete, and linting.

```powershell
# Navigate to the API app
cd apps/api

# Create virtual environment
python -m venv .venv

# Activate it
.venv\Scripts\Activate.ps1

# Install all dependencies including dev tools
uv pip install -e ".[dev]"
```

### Verify Python tooling

```powershell
# Linter
ruff check .
# Should return: All checks passed.

# Type checker
mypy app/
# Should return: Success: no issues found

# Tests (none yet at Phase 0 — will grow through phases)
pytest tests/ -q
```

---

## Section 13 — Install Local Node Dependencies (for IDE support)

```powershell
# Navigate to the frontend app
cd apps/web

# Install dependencies
pnpm install

# Verify TypeScript types
pnpm type-check

# Verify linting
pnpm lint
```

---

## Daily Development Commands

These are the commands you will use every day:

```powershell
# Start all services
docker compose up

# Start in background (detached)
docker compose up -d

# Stop all services
docker compose down

# Rebuild after Dockerfile or dependency changes
docker compose up --build

# View logs (all services)
docker compose logs -f

# View logs (specific service)
docker compose logs -f api
docker compose logs -f worker

# Run a migration after schema changes
docker compose exec api alembic upgrade head

# Open a Python shell inside the API container
docker compose exec api python

# Run backend tests
docker compose exec api pytest tests/unit/ -q

# Run linter inside container
docker compose exec api ruff check .
```

---

## Troubleshooting

### Docker says "port already in use"

Another process is using one of the required ports. Find and stop it:

```powershell
# Find what's using port 5432 (PostgreSQL)
netstat -ano | findstr :5432

# Kill the process (replace PID with the number from above)
taskkill /PID <PID> /F
```

Common conflicts: a local PostgreSQL installation, another Redis instance, or a previous Docker container that did not stop cleanly.

---

### PowerShell says "running scripts is disabled"

```powershell
# Run once as Administrator
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

### `docker compose exec api alembic upgrade head` fails with "no such service"

The API container is not running. Start services first:

```powershell
docker compose up -d
# Wait 10 seconds for containers to be healthy, then retry
```

---

### OpenAI API returns 401 Unauthorized

Your `OPENAI_API_KEY` in `.env` is wrong or missing. Check:

```powershell
# View the key set in the running container (shows only first/last chars)
docker compose exec api python -c "import os; k=os.environ.get('OPENAI_API_KEY','NOT SET'); print(k[:8]+'...'+k[-4:] if len(k)>12 else k)"
```

If it prints `NOT SET`, the `.env` file is not being loaded. Confirm the `.env` file is in the project root (same folder as `docker-compose.yml`).

---

### MinIO bucket does not exist

The bucket is not auto-created. Create it manually via the MinIO console:

1. Open `http://localhost:9001`
2. Log in with `MINIO_ROOT_USER` / `MINIO_ROOT_PASSWORD`
3. Click **Buckets → Create Bucket**
4. Name: `siramap-resumes`
5. Leave all defaults → **Create**

---

## Environment Summary

After completing all sections, you will have:

| Service | URL | Purpose |
|---|---|---|
| Frontend | http://localhost:3000 | Next.js UI |
| API | http://localhost:8000 | FastAPI endpoints |
| API Docs | http://localhost:8000/docs | Swagger UI (dev only) |
| MinIO Console | http://localhost:9001 | Object storage admin |
| PostgreSQL | localhost:5432 | Primary database |
| Redis | localhost:6379 | Queue + cache |

And the following tools installed on your machine:

| Tool | Verify command |
|---|---|
| Git | `git --version` |
| Node.js 20 | `node --version` |
| pnpm | `pnpm --version` |
| Python 3.12 | `python --version` |
| uv | `uv --version` |
| Docker Desktop | `docker --version` |
| VS Code | `code --version` |

---

## Related Documents

- [`development-workflow.md`](./development-workflow.md) — branching, commits, PR process
- [`roadmap.md`](./roadmap.md) — what to build in what order
- [`milestones.md`](./milestones.md) — phase exit conditions
- [`../05-architecture/infrastructure.md`](../05-architecture/infrastructure.md) — Docker Compose config detail
- [`deployment-plan.md`](./deployment-plan.md) — production deployment (Phase 8)
