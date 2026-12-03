from datetime import datetime, timedelta, timezone
from typing import Any
import uuid

from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import redis.asyncio as aioredis

from app.config import get_settings
from app.core.redis import get_redis

settings = get_settings()

# ── Password hashing ───────────────────────────────────────────────────────
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)


def hash_password(plain: str) -> str:
    return pwd_context.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


# ── JWT token creation ─────────────────────────────────────────────────────
def _create_token(
    subject: str,
    token_type: str,
    expires_delta: timedelta,
    extra: dict[str, Any] | None = None,
) -> str:
    jti = str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": subject,
        "type": token_type,
        "jti": jti,
        "iat": now,
        "exp": now + expires_delta,
    }
    if extra:
        payload.update(extra)
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_access_token(user_id: str) -> str:
    return _create_token(
        subject=user_id,
        token_type="access",
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
    )


def create_refresh_token(user_id: str) -> str:
    return _create_token(
        subject=user_id,
        token_type="refresh",
        expires_delta=timedelta(days=settings.refresh_token_expire_days),
    )


def decode_token(token: str) -> dict[str, Any]:
    """Decode and return payload. Raises JWTError on failure."""
    return jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
    )


# ── Token blocklist (Redis) ────────────────────────────────────────────────
BLOCKLIST_PREFIX = "token:blocklist:"


async def blocklist_token(jti: str, expires_in: int, redis: aioredis.Redis) -> None:
    """Add a JTI to the Redis blocklist with TTL matching token expiry."""
    await redis.setex(f"{BLOCKLIST_PREFIX}{jti}", expires_in, "1")


async def is_token_blocked(jti: str, redis: aioredis.Redis) -> bool:
    return await redis.exists(f"{BLOCKLIST_PREFIX}{jti}") == 1


# ── Bearer token extractor ─────────────────────────────────────────────────
_bearer = HTTPBearer(auto_error=False)


async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    redis: aioredis.Redis = Depends(get_redis),
) -> str:
    """
    FastAPI dependency.
    Extracts and validates the Bearer access token.
    Returns the user_id string.
    """
    exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Not authenticated",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if not credentials:
        raise exc
    try:
        payload = decode_token(credentials.credentials)
    except JWTError:
        raise exc

    if payload.get("type") != "access":
        raise exc

    jti: str | None = payload.get("jti")
    if jti and await is_token_blocked(jti, redis):
        raise exc

    user_id: str | None = payload.get("sub")
    if not user_id:
        raise exc

    return user_id


def get_refresh_token_from_cookie(request: Request) -> str:
    """Extract refresh token from HTTP-only cookie."""
    token = request.cookies.get("refresh_token")
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token missing",
        )
    return token
