# SiraMap

**Resume intelligence for your next career move.**

SiraMap is a resume-analysis workspace for reviewing a resume, understanding its strengths and gaps, and relating it to a target role. The repository contains a React web app and a FastAPI backend, with local database, cache, and object-storage services available through Docker Compose.

## Features

- Resume workspace with PDF upload and resume-review experiences.
- Role and job-profile API for organizing target opportunities.
- Account registration, email/password sign-in, and Google OAuth.
- Session restoration, refresh-token rotation, logout, and account management.
- Resume, job, and analysis API resources protected by authenticated ownership checks.
- Local backend dependencies: PostgreSQL with pgvector, Redis, and S3-compatible RustFS.

## Authentication

The web app uses the FastAPI authentication API under `/api/v1/auth`. The backend supports:

1. **Email and password:** register or sign in with a validated email and password.
2. **Google OAuth:** redirect to Google, validate the OAuth state on callback, and sign in or create an account using a verified Google email.
3. **Persistent sessions:** short-lived access JWTs are held in frontend memory. Refresh JWTs are sent in an `HttpOnly`, `SameSite=Lax` cookie and rotated when refreshed.
4. **Session revocation:** logout blocklists active token IDs in Redis and clears the refresh cookie.
5. **Account management:** retrieve and update the signed-in profile, or request account deletion.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/api/v1/auth/register` | Create an account |
| `POST` | `/api/v1/auth/login` | Sign in with email and password |
| `POST` | `/api/v1/auth/refresh` | Rotate the refresh token and issue a new access token |
| `DELETE` | `/api/v1/auth/logout` | Revoke the current session |
| `GET` | `/api/v1/auth/me` | Return the signed-in user's profile |
| `PATCH` | `/api/v1/auth/profile` | Update the user's name or email |
| `DELETE` | `/api/v1/auth/account` | Soft-delete the signed-in account |
| `GET` | `/api/v1/auth/google` | Start Google OAuth |
| `GET` | `/api/v1/auth/google/callback` | Complete Google OAuth |

Access tokens expire after 15 minutes and refresh tokens after 7 days by default. These values are configurable with environment variables. Email verification and password-reset flows are not currently implemented.

### Configure Google OAuth (optional)

1. Create a Google OAuth client with the **Web application** type.
2. Add this authorized redirect URI:

   ```text
   http://localhost:8000/api/v1/auth/google/callback
   ```

3. Set `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` in your local `.env`.
4. Ensure `GOOGLE_REDIRECT_URI` matches the redirect URI registered with Google.

Without these credentials, email/password authentication remains available; Google sign-in reports that it is not configured.

## Repository layout

```text
apps/
  web/                 React Router + TypeScript frontend
  api/                 Primary FastAPI service
  legacy-api/          Preserved earlier authentication API
docs/                  Product, architecture, and development documentation
docker-compose.yml     Local API and dependency services
```

The root `package.json` is an npm workspace wrapper for the web app, so frontend commands can be run from the repository root.

## Requirements

- Node.js 20 or later and npm
- Docker Desktop with Docker Compose

Python is only needed if you choose to run the API outside Docker.

## Quick start

### 1. Start the backend

From the repository root in PowerShell:

```powershell
docker compose --env-file .env.example up --build api
```

Compose starts the API with local PostgreSQL/pgvector, Redis, and RustFS. The API is available at:

- Health check: <http://localhost:8000/health>
- Interactive API docs: <http://localhost:8000/docs>

The local database, cache, and object-storage services are available to each other on Docker's internal network. Only the API is published to the host on port `8000`.

To run the backend in the background:

```powershell
docker compose --env-file .env.example up --build -d api
```

Follow API logs and stop the stack with:

```powershell
docker compose --env-file .env.example logs -f api
docker compose --env-file .env.example down
```

### 2. Start the web app

In another terminal:

```powershell
npm install
npm run dev
```

Open <http://localhost:5173>. The frontend uses `http://localhost:8000/api/v1` as its default API URL. Set `VITE_API_URL` if the API is hosted elsewhere.

### Use your own configuration

Copy `.env.example` to `.env` **if you do not already have a `.env` file**, then update the values. Keep `.env` private and untracked. Start Compose without the explicit `--env-file .env.example` option so it reads your `.env` values:

```powershell
docker compose up --build api
```

To use Supabase instead of the local PostgreSQL container, set `DATABASE_URL` to the PostgreSQL connection URI and ensure it is reachable from Docker. Do not use a Supabase API key as a database connection string.

## Development and validation

Run frontend checks from the repository root:

```powershell
npm run typecheck
npm run build
```

Validate the Compose configuration:

```powershell
docker compose --env-file .env.example config --quiet
```

The API container applies Alembic migrations before starting the development server.

## Technology

| Area | Stack |
| --- | --- |
| Web | React 19, React Router 7, TypeScript, Vite |
| API | Python 3.12, FastAPI, Pydantic |
| Persistence | PostgreSQL, SQLAlchemy async, Alembic, pgvector |
| Sessions and task queue | Redis, Celery |
| Resume object storage | RustFS locally; S3-compatible storage configuration |
| Authentication | JWT access and refresh tokens, bcrypt password hashing, Google OAuth |

## Security notes

- Values in `.env.example` are for local development only. Replace development passwords and `JWT_SECRET_KEY` before deploying.
- Configure HTTPS and an HTTPS Google callback in deployed environments.
- Never commit `.env`, provider credentials, or production secrets.
- The frontend keeps access tokens in memory rather than persistent browser storage; refresh tokens are stored in an HTTP-only cookie.

## Project status

Authentication endpoints and session handling are implemented. Resume, job, and analysis APIs are present; background resume parsing and analysis task dispatch are still marked as future work in the API. Review the [architecture and development docs](./docs/README.md) for additional project context.
