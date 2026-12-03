import uuid
from datetime import datetime, timezone
from fastapi import HTTPException, status
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
import bcrypt
from app.models import User, RefreshToken
from app.schemas import AuthUser, TokenResponse
from app.auth.jwt import (
    create_access_token,
    generate_refresh_token,
    hash_refresh_token,
    refresh_token_expiry,
)


# ── Password helpers ─────────────────────────────────────────────────────────

def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


# ── Token builders ───────────────────────────────────────────────────────────

def build_token_response(user: User) -> tuple[TokenResponse, str]:
    """Returns (TokenResponse, raw_refresh_token)."""
    access = create_access_token(str(user.id))
    raw_refresh = generate_refresh_token()
    return (
        TokenResponse(access_token=access, user=AuthUser.from_orm_user(user)),
        raw_refresh,
    )


async def store_refresh_token(db: AsyncSession, user_id: uuid.UUID, raw_token: str) -> None:
    rt = RefreshToken(
        user_id=user_id,
        token_hash=hash_refresh_token(raw_token),
        expires_at=refresh_token_expiry(),
    )
    db.add(rt)
    await db.flush()


# ── Register ─────────────────────────────────────────────────────────────────

async def register_user(
    db: AsyncSession, name: str, email: str, password: str
) -> tuple[TokenResponse, str]:
    # Check for existing user
    result = await db.execute(select(User).where(User.email == email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        name=name.strip(),
        email=email.lower().strip(),
        hashed_password=hash_password(password),
    )
    db.add(user)
    await db.flush()  # get user.id

    token_resp, raw_refresh = build_token_response(user)
    await store_refresh_token(db, user.id, raw_refresh)
    return token_resp, raw_refresh


# ── Login ────────────────────────────────────────────────────────────────────

async def login_user(
    db: AsyncSession, email: str, password: str
) -> tuple[TokenResponse, str]:
    result = await db.execute(select(User).where(User.email == email.lower().strip()))
    user = result.scalar_one_or_none()

    if not user or not user.hashed_password or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    token_resp, raw_refresh = build_token_response(user)
    await store_refresh_token(db, user.id, raw_refresh)
    return token_resp, raw_refresh


# ── Logout ───────────────────────────────────────────────────────────────────

async def logout_user(db: AsyncSession, raw_token: str | None) -> None:
    if not raw_token:
        return
    token_hash = hash_refresh_token(raw_token)
    await db.execute(
        delete(RefreshToken).where(RefreshToken.token_hash == token_hash)
    )


# ── Refresh ──────────────────────────────────────────────────────────────────

async def refresh_session(
    db: AsyncSession, raw_token: str | None
) -> tuple[TokenResponse, str]:
    if not raw_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="No refresh token.")

    token_hash = hash_refresh_token(raw_token)
    result = await db.execute(
        select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    )
    rt = result.scalar_one_or_none()

    if not rt:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token.")

    if rt.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        await db.delete(rt)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token expired.")

    # Rotate: delete old, issue new
    user_id = rt.user_id
    await db.delete(rt)

    user_result = await db.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found.")

    token_resp, new_raw_refresh = build_token_response(user)
    await store_refresh_token(db, user.id, new_raw_refresh)
    return token_resp, new_raw_refresh


# ── Google OAuth upsert ───────────────────────────────────────────────────────

async def upsert_google_user(
    db: AsyncSession, google_info: dict
) -> tuple[TokenResponse, str]:
    google_id: str = google_info["sub"]
    email: str = google_info.get("email", "").lower().strip()
    name: str = google_info.get("name", "") or google_info.get("email", "")
    avatar_url: str | None = google_info.get("picture")
    email_verified: bool = google_info.get("email_verified", False)

    # Try find by google_id first, then by email
    result = await db.execute(select(User).where(User.google_id == google_id))
    user = result.scalar_one_or_none()

    if not user and email:
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

    if user:
        # Update OAuth fields
        user.google_id = google_id
        if avatar_url:
            user.avatar_url = avatar_url
        if email_verified:
            user.email_verified = True
    else:
        user = User(
            name=name,
            email=email,
            google_id=google_id,
            avatar_url=avatar_url,
            email_verified=email_verified,
        )
        db.add(user)
        await db.flush()

    token_resp, raw_refresh = build_token_response(user)
    await store_refresh_token(db, user.id, raw_refresh)
    return token_resp, raw_refresh
