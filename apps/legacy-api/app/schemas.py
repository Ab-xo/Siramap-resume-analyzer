from pydantic import BaseModel, EmailStr


# ── Auth user (matches frontend AuthUser interface) ──────────────────────────

class AuthUser(BaseModel):
    id: str  # UUID as string for JSON
    email: str
    name: str
    avatar_url: str | None
    email_verified: bool

    model_config = {"from_attributes": True}

    @classmethod
    def from_orm_user(cls, user) -> "AuthUser":
        return cls(
            id=str(user.id),
            email=user.email,
            name=user.name,
            avatar_url=user.avatar_url,
            email_verified=user.email_verified,
        )


# ── Token response (matches frontend TokenResponse interface) ────────────────

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: AuthUser


# ── Request bodies ───────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UpdateProfileRequest(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
