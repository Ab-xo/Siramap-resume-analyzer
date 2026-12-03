from contextlib import asynccontextmanager
from urllib.parse import urlsplit

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.config import get_settings
from app.api.v1 import api_router

settings = get_settings()

# In local development, Vite may move to another port or be opened through
# 127.0.0.1 instead of localhost. Keep production origins explicitly configured.
frontend_host = urlsplit(settings.frontend_url).hostname
local_frontend_origin_regex = (
    r"^https?://(?:localhost|127\.0\.0\.1)(?::\d+)?$"
    if frontend_host in {"localhost", "127.0.0.1"}
    else None
)

# ── Rate limiter ───────────────────────────────────────────────────────────
limiter = Limiter(key_func=get_remote_address)


# ── Lifespan (startup / shutdown) ─────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: could run migrations or warm-up caches here
    yield
    # Shutdown: clean up connections
    from app.core.redis import get_redis_pool
    pool = get_redis_pool()
    await pool.aclose()


# ── App init ───────────────────────────────────────────────────────────────
app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ── CORS ───────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_origin_regex=local_frontend_origin_regex,
    allow_credentials=True,          # required for cookies
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routes ─────────────────────────────────────────────────────────────────
app.include_router(api_router)


# ── Health check ───────────────────────────────────────────────────────────
@app.get("/health", tags=["health"])
async def health():
    return {"status": "ok", "version": "0.1.0"}
