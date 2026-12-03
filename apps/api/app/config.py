from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ── App ────────────────────────────────────────────────────────────────
    app_name: str = "AI Resume Analyzer API"
    debug: bool = False
    frontend_url: str = "http://localhost:5173"

    # ── Database ───────────────────────────────────────────────────────────
    database_url: str  # postgresql+asyncpg://user:pass@host/db

    # ── Supabase ───────────────────────────────────────────────────────────
    supabase_url: str = "https://zptqclygueqqeixzmlll.supabase.co"
    supabase_anon_key: str = "sb_publishable_iXHOgLDOGlxRaan2SRt1Bg_ix20HJ__"
    supabase_service_role_key: str = ""

    # ── Redis ──────────────────────────────────────────────────────────────
    redis_url: str  # redis://:password@host:6379/0

    # ── JWT ────────────────────────────────────────────────────────────────
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    # ── Google OAuth ────────────────────────────────────────────────────────
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/api/v1/auth/google/callback"

    # ── Object Storage ─────────────────────────────────────────────────────
    s3_endpoint_url: str = "http://localhost:9000"
    s3_access_key: str = "minio_user"
    s3_secret_key: str = "minio_pass123"
    s3_bucket_name: str = "resumes"
    s3_region: str = "us-east-1"
    s3_secure: bool = False

    # ── Celery ─────────────────────────────────────────────────────────────
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    # ── OpenAI (Phase 2+) ──────────────────────────────────────────────────
    openai_api_key: str = ""


@lru_cache

def get_settings() -> Settings:
    return Settings()