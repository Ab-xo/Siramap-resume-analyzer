# SiraMap AI Resume Analyzer — Backend

FastAPI backend with async PostgreSQL, JWT auth, and Google OAuth.

---

## Prerequisites

- Python 3.11+
- PostgreSQL (Windows installer from [postgresql.org](https://www.postgresql.org/download/windows/))

---

## Installation

```bash
cd apps/legacy-api
pip install -r requirements.txt
```

Copy the example env file and fill in your values:

```bash
copy .env.example .env
```

---

## PostgreSQL Setup

1. Install PostgreSQL using the Windows installer from postgresql.org
2. Open **pgAdmin** or the **SQL Shell (psql)** from your Start Menu
3. Run these SQL commands:

```sql
CREATE USER siramap_user WITH PASSWORD 'yourpassword';
CREATE DATABASE siramap_dev OWNER siramap_user;
```

4. Update your `.env` file:

```
DATABASE_URL=postgresql+asyncpg://siramap_user:yourpassword@localhost:5432/siramap_dev
```

---

## Run Alembic Migrations

From the repository root:

```bash
cd apps/legacy-api
alembic revision --autogenerate -m "initial"
alembic upgrade head
```

This creates the `users` and `refresh_tokens` tables.

---

## Start the Server

```bash
uvicorn main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`.

Interactive docs (Swagger UI): `http://localhost:8000/docs`

---

## Google OAuth Setup

1. Go to [console.cloud.google.com](https://console.cloud.google.com)
2. Create a project (or select an existing one)
3. Navigate to **APIs & Services → Credentials**
4. Click **Create Credentials → OAuth 2.0 Client ID**
5. Select **Web application**
6. Under **Authorized redirect URIs**, add:
   ```
   http://localhost:8000/api/v1/auth/google/callback
   ```
7. Copy the **Client ID** and **Client Secret** into your `.env`:
   ```
   GOOGLE_CLIENT_ID=your-client-id-here
   GOOGLE_CLIENT_SECRET=your-client-secret-here
   ```

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Health check |
| `POST` | `/api/v1/auth/register` | Register with email + password |
| `POST` | `/api/v1/auth/login` | Login with email + password |
| `DELETE` | `/api/v1/auth/logout` | Logout (clears refresh token cookie) |
| `POST` | `/api/v1/auth/refresh` | Refresh access token using cookie |
| `GET` | `/api/v1/auth/me` | Get current user profile |
| `PATCH` | `/api/v1/auth/profile` | Update name or email |
| `DELETE` | `/api/v1/auth/account` | Delete account |
| `GET` | `/api/v1/auth/google` | Start Google OAuth flow |
| `GET` | `/api/v1/auth/google/callback` | Google OAuth callback |

---

## Security Notes

- Access tokens expire in 15 minutes (configurable via `ACCESS_TOKEN_EXPIRE_MINUTES`)
- Refresh tokens are stored hashed (SHA-256) and rotated on every use
- Set `secure=True` on the refresh cookie when deploying to HTTPS in production
- Change `SECRET_KEY` to a strong random 32+ character string before deploying
