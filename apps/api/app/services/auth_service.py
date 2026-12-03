from datetime import timedelta

import httpx
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as aioredis

from app.config import get_settings
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    blocklist_token,
    is_token_blocked,
)
from app.core.exceptions import (
    ConflictException,
    UnauthorizedException,
    BadRequestException,
)
from app.models.user import User
from app.repositories.user_repo import UserRepository
from app.schemas.auth import TokenResponse, UserResponse

settings = get_settings()

GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v3/userinfo"


def _make_token_response(user: User) -> tuple[TokenResponse, str]:
    """Return (TokenResponse with access_token, refresh_token_string)."""
    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)
    return (
        TokenResponse(
            access_token=access_token,
            user=UserResponse.model_validate(user),
        ),
        refresh_token,
    )


class AuthService:
    def __init__(self, db: AsyncSession, redis: aioredis.Redis):
        self.repo = UserRepository(db)
        self.redis = redis

    # ── Register ───────────────────────────────────────────────────────────
    async def register(
        self, name: str, email: str, password: str
    ) -> tuple[TokenResponse, str]:
        existing = await self.repo.get_by_email(email)
        if existing:
            raise ConflictException("An account with this email already exists.")

        user = await self.repo.create(
            name=name,
            email=email,
            password_hash=hash_password(password),
        )
        return _make_token_response(user)

    # ── Login ──────────────────────────────────────────────────────────────
    async def login(self, email: str, password: str) -> tuple[TokenResponse, str]:
        user = await self.repo.get_by_email(email)
        if not user or not user.password_hash:
            raise UnauthorizedException("Email or password is incorrect.")
        if not verify_password(password, user.password_hash):
            raise UnauthorizedException("Email or password is incorrect.")
        return _make_token_response(user)

    # ── Logout ─────────────────────────────────────────────────────────────
    async def logout(self, access_token: str, refresh_token: str) -> None:
        """Blocklist both the access token and refresh token JTIs."""
        for token in (access_token, refresh_token):
            try:
                payload = decode_token(token)
                jti: str = payload["jti"]
                exp: int = payload["exp"]
                from datetime import datetime, timezone
                ttl = int(exp - datetime.now(timezone.utc).timestamp())
                if ttl > 0:
                    await blocklist_token(jti, ttl, self.redis)
            except (JWTError, KeyError):
                pass  # already expired or malformed — safe to ignore

    # ── Refresh ────────────────────────────────────────────────────────────
    async def refresh(self, refresh_token: str) -> tuple[TokenResponse, str]:
        try:
            payload = decode_token(refresh_token)
        except JWTError:
            raise UnauthorizedException("Invalid or expired refresh token.")

        if payload.get("type") != "refresh":
            raise UnauthorizedException("Invalid token type.")

        jti: str | None = payload.get("jti")
        if jti and await is_token_blocked(jti, self.redis):
            raise UnauthorizedException("Session has been revoked. Please sign in again.")

        user_id: str | None = payload.get("sub")
        if not user_id:
            raise UnauthorizedException("Invalid token.")

        user = await self.repo.get_by_id(user_id)
        if not user:
            raise UnauthorizedException("User not found.")

        # Rotate: blocklist old refresh token, issue new pair
        if jti:
            from datetime import datetime, timezone
            ttl = int(payload["exp"] - datetime.now(timezone.utc).timestamp())
            if ttl > 0:
                await blocklist_token(jti, ttl, self.redis)

        return _make_token_response(user)

    # ── Google OAuth ───────────────────────────────────────────────────────
    async def exchange_google_code(self, code: str) -> tuple[TokenResponse, str]:
        """Exchange Google auth code for user info, then login or register."""
        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                token_resp = await client.post(
                    GOOGLE_TOKEN_URL,
                    data={
                        "code": code,
                        "client_id": settings.google_client_id,
                        "client_secret": settings.google_client_secret,
                        "redirect_uri": settings.google_redirect_uri,
                        "grant_type": "authorization_code",
                    },
                )
                token_resp.raise_for_status()
                google_access_token = token_resp.json().get("access_token")
                if not google_access_token:
                    raise BadRequestException("Google did not return an access token.")

                info_resp = await client.get(
                    GOOGLE_USERINFO_URL,
                    headers={"Authorization": f"Bearer {google_access_token}"},
                )
                info_resp.raise_for_status()
                info = info_resp.json()
            except httpx.HTTPError as exc:
                raise BadRequestException(
                    "Google authentication failed. Please try again."
                ) from exc

        google_id: str = info.get("sub", "")
        email: str = info.get("email", "").strip().lower()
        email_verified: bool = info.get("email_verified") is True
        if not google_id or not email or not email_verified:
            raise BadRequestException(
                "Google sign-in requires an account with a verified email address."
            )

        name: str = info.get("name", email.split("@")[0])
        avatar_url: str | None = info.get("picture")

        # Check if user exists by google_id first, then by email
        user = await self.repo.get_by_google_id(google_id)

        if not user:
            user = await self.repo.get_by_email(email)
            if user:
                # Link Google to existing email account
                user = await self.repo.update(
                    user,
                    name=name,
                    google_id=google_id,
                    avatar_url=avatar_url or user.avatar_url,
                    email_verified=True,
                )
            else:
                # New user via Google
                user = await self.repo.create(
                    name=name,
                    email=email,
                    google_id=google_id,
                    avatar_url=avatar_url,
                    email_verified=email_verified,
                )

        return _make_token_response(user)

    # ── Get current user ───────────────────────────────────────────────────
    async def get_me(self, user_id: str) -> User:
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise UnauthorizedException("User not found.")
        return user

    # ── Update profile ─────────────────────────────────────────────────────
    async def update_profile(
        self, user_id: str, name: str | None, email: str | None
    ) -> User:
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise UnauthorizedException("User not found.")

        updates: dict = {}
        if name:
            updates["name"] = name
        if email and email != user.email:
            existing = await self.repo.get_by_email(email)
            if existing:
                raise ConflictException("This email is already in use.")
            updates["email"] = email
            updates["email_verified"] = False

        if updates:
            user = await self.repo.update(user, **updates)
        return user

    # ── Delete account ─────────────────────────────────────────────────────
    async def delete_account(
        self, user_id: str, access_token: str, refresh_token: str
    ) -> None:
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise UnauthorizedException("User not found.")
        await self.logout(access_token, refresh_token)
        await self.repo.soft_delete(user)
