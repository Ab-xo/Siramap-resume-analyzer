import logging
import secrets
from urllib.parse import urlencode, urlsplit

from fastapi import APIRouter, Depends, Response, Request, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as aioredis

from app.config import get_settings
from app.core.database import get_db
from app.core.redis import get_redis
from app.core.security import get_current_user_id, get_refresh_token_from_cookie
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    UpdateProfileRequest,
    TokenResponse,
    UserResponse,
    MessageResponse,
)
from app.services.auth_service import AuthService

settings = get_settings()
router = APIRouter(prefix="/auth", tags=["auth"])
logger = logging.getLogger(__name__)

COOKIE_SECURE = urlsplit(settings.google_redirect_uri).scheme == "https"
GOOGLE_STATE_COOKIE = "google_oauth_state"
GOOGLE_STATE_COOKIE_PATH = "/api/v1/auth/google"
REFRESH_COOKIE_OPTS = dict(
    key="refresh_token",
    httponly=True,
    secure=COOKIE_SECURE,
    samesite="lax",
    max_age=settings.refresh_token_expire_days * 86_400,
    path="/api/v1/auth",         # Scope cookie to auth endpoints only
)


def _set_refresh_cookie(response: Response, token: str) -> None:
    response.set_cookie(value=token, **REFRESH_COOKIE_OPTS)


def _clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(key="refresh_token", path="/api/v1/auth")


def _google_error_redirect(error: str) -> RedirectResponse:
    redirect = RedirectResponse(
        url=f"{settings.frontend_url}/auth?error={error}",
        status_code=302,
    )
    redirect.delete_cookie(
        key=GOOGLE_STATE_COOKIE,
        path=GOOGLE_STATE_COOKIE_PATH,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
    )
    return redirect


# ── Register ───────────────────────────────────────────────────────────────
@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    body: RegisterRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis),
):
    svc = AuthService(db, redis)
    token_resp, refresh_token = await svc.register(body.name, body.email, body.password)
    _set_refresh_cookie(response, refresh_token)
    return token_resp


# ── Login ──────────────────────────────────────────────────────────────────
@router.post("/login", response_model=TokenResponse)
async def login(
    body: LoginRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis),
):
    svc = AuthService(db, redis)
    token_resp, refresh_token = await svc.login(body.email, body.password)
    _set_refresh_cookie(response, refresh_token)
    return token_resp


# ── Logout ─────────────────────────────────────────────────────────────────
@router.delete("/logout", response_model=MessageResponse)
async def logout(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis),
    user_id: str = Depends(get_current_user_id),
):
    # Extract tokens for blocklisting
    auth_header = request.headers.get("Authorization", "")
    access_token = auth_header.removeprefix("Bearer ").strip()
    refresh_token = request.cookies.get("refresh_token", "")

    svc = AuthService(db, redis)
    await svc.logout(access_token, refresh_token)
    _clear_refresh_cookie(response)
    return MessageResponse(message="Signed out successfully.")


# ── Refresh ────────────────────────────────────────────────────────────────
@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis),
):
    refresh_token = get_refresh_token_from_cookie(request)
    svc = AuthService(db, redis)
    token_resp, new_refresh = await svc.refresh(refresh_token)
    _set_refresh_cookie(response, new_refresh)
    return token_resp


# ── Get current user ───────────────────────────────────────────────────────
@router.get("/me", response_model=UserResponse)
async def get_me(
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis),
    user_id: str = Depends(get_current_user_id),
):
    svc = AuthService(db, redis)
    user = await svc.get_me(user_id)
    return UserResponse.model_validate(user)


# ── Update profile ─────────────────────────────────────────────────────────
@router.patch("/profile", response_model=UserResponse)
async def update_profile(
    body: UpdateProfileRequest,
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis),
    user_id: str = Depends(get_current_user_id),
):
    svc = AuthService(db, redis)
    user = await svc.update_profile(user_id, body.name, body.email)
    return UserResponse.model_validate(user)


# ── Delete account ─────────────────────────────────────────────────────────
@router.delete("/account", response_model=MessageResponse)
async def delete_account(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis),
    user_id: str = Depends(get_current_user_id),
):
    auth_header = request.headers.get("Authorization", "")
    access_token = auth_header.removeprefix("Bearer ").strip()
    refresh_token = request.cookies.get("refresh_token", "")

    svc = AuthService(db, redis)
    await svc.delete_account(user_id, access_token, refresh_token)
    _clear_refresh_cookie(response)
    return MessageResponse(message="Your account has been deleted.")


# ── Google OAuth — Step 1: redirect to Google ─────────────────────────────
@router.get("/google")
async def google_login():
    if not settings.google_client_id or not settings.google_client_secret:
        return _google_error_redirect("google_not_configured")

    state = secrets.token_urlsafe(32)
    params = {
        "client_id": settings.google_client_id,
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": "openid email profile",
        "access_type": "offline",
        "prompt": "select_account",
        "state": state,
    }
    google_auth_url = f"https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}"
    redirect = RedirectResponse(url=google_auth_url)
    redirect.set_cookie(
        key=GOOGLE_STATE_COOKIE,
        value=state,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
        max_age=600,
        path=GOOGLE_STATE_COOKIE_PATH,
    )
    return redirect


# ── Google OAuth — Step 2: handle callback ────────────────────────────────
@router.get("/google/callback")
async def google_callback(
    request: Request,
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
    db: AsyncSession = Depends(get_db),
    redis: aioredis.Redis = Depends(get_redis),
):
    expected_state = request.cookies.get(GOOGLE_STATE_COOKIE)
    if (
        not state
        or not expected_state
        or not secrets.compare_digest(state, expected_state)
    ):
        return _google_error_redirect("google_failed")

    if error or not code:
        return _google_error_redirect("google_denied")

    svc = AuthService(db, redis)
    try:
        token_resp, refresh_token = await svc.exchange_google_code(code)
    except Exception:
        logger.exception("Google OAuth callback failed")
        return _google_error_redirect("google_failed")

    # Redirect to frontend with access token in URL fragment (memory-only on client)
    redirect = RedirectResponse(
        url=f"{settings.frontend_url}/auth/callback#access_token={token_resp.access_token}",
        status_code=302,
    )
    redirect.set_cookie(value=refresh_token, **REFRESH_COOKIE_OPTS)
    redirect.delete_cookie(
        key=GOOGLE_STATE_COOKIE,
        path=GOOGLE_STATE_COOKIE_PATH,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
    )
    return redirect
