from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import get_settings
from app.database import get_db
from app.models import User
from app.schemas import AuthUser, TokenResponse, RegisterRequest, LoginRequest, UpdateProfileRequest
from app.auth import service
from app.auth.google import exchange_code_for_tokens, get_google_auth_url, get_google_user_info
from app.auth.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])
settings = get_settings()

REFRESH_COOKIE = "refresh_token"
COOKIE_OPTS: dict = {
    "key": REFRESH_COOKIE,
    "httponly": True,
    "secure": False,  # Set True in production (HTTPS)
    "samesite": "lax",
    "max_age": settings.refresh_token_expire_days * 24 * 3600,
    "path": "/",
}


def _set_refresh_cookie(response: Response, raw_token: str) -> None:
    response.set_cookie(value=raw_token, **COOKIE_OPTS)


def _clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(key=REFRESH_COOKIE, path="/", httponly=True, samesite="lax")


# ── Register ─────────────────────────────────────────────────────────────────

@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    body: RegisterRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    if len(body.password) < 8:
        raise HTTPException(status_code=422, detail="Password must be at least 8 characters.")
    token_resp, raw_refresh = await service.register_user(db, body.name, body.email, body.password)
    _set_refresh_cookie(response, raw_refresh)
    return token_resp


# ── Login ─────────────────────────────────────────────────────────────────────

@router.post("/login", response_model=TokenResponse)
async def login(
    body: LoginRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    token_resp, raw_refresh = await service.login_user(db, body.email, body.password)
    _set_refresh_cookie(response, raw_refresh)
    return token_resp


# ── Logout ────────────────────────────────────────────────────────────────────

@router.delete("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    raw_token = request.cookies.get(REFRESH_COOKIE)
    await service.logout_user(db, raw_token)
    _clear_refresh_cookie(response)


# ── Refresh ────────────────────────────────────────────────────────────────────

@router.post("/refresh", response_model=TokenResponse)
async def refresh(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    raw_token = request.cookies.get(REFRESH_COOKIE)
    token_resp, new_raw = await service.refresh_session(db, raw_token)
    _set_refresh_cookie(response, new_raw)
    return token_resp


# ── Me ─────────────────────────────────────────────────────────────────────────

@router.get("/me", response_model=AuthUser)
async def me(current_user: User = Depends(get_current_user)):
    return AuthUser.from_orm_user(current_user)


# ── Update profile ──────────────────────────────────────────────────────────────

@router.patch("/profile", response_model=AuthUser)
async def update_profile(
    body: UpdateProfileRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if body.name is not None:
        current_user.name = body.name.strip()
    if body.email is not None:
        from sqlalchemy import select
        from app.models import User as UserModel
        result = await db.execute(
            select(UserModel).where(
                UserModel.email == str(body.email).lower(),
                UserModel.id != current_user.id,
            )
        )
        if result.scalar_one_or_none():
            raise HTTPException(status_code=409, detail="Email already in use.")
        current_user.email = str(body.email).lower()
    db.add(current_user)
    return AuthUser.from_orm_user(current_user)


# ── Delete account ──────────────────────────────────────────────────────────────

@router.delete("/account", status_code=status.HTTP_204_NO_CONTENT)
async def delete_account(
    response: Response,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await db.delete(current_user)
    _clear_refresh_cookie(response)


# ── Google OAuth: start ─────────────────────────────────────────────────────────

@router.get("/google")
async def google_login():
    url = get_google_auth_url()
    return RedirectResponse(url, status_code=302)


# ── Google OAuth: callback ──────────────────────────────────────────────────────

@router.get("/google/callback")
async def google_callback(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
    code: str | None = None,
    error: str | None = None,
):
    frontend_url = settings.frontend_url

    if error or not code:
        return RedirectResponse(
            f"{frontend_url}/auth?error=google_denied", status_code=302
        )

    try:
        tokens = await exchange_code_for_tokens(code)
        google_access_token = tokens["access_token"]
        user_info = await get_google_user_info(google_access_token)
        token_resp, raw_refresh = await service.upsert_google_user(db, user_info)
    except Exception:
        return RedirectResponse(
            f"{frontend_url}/auth?error=google_failed", status_code=302
        )

    # Redirect to frontend with access_token in hash fragment
    # The auth.tsx useEffect already handles extracting #access_token=xxx
    redirect = RedirectResponse(
        f"{frontend_url}/auth?next=/#access_token={token_resp.access_token}",
        status_code=302,
    )
    redirect.set_cookie(value=raw_refresh, **COOKIE_OPTS)
    return redirect
