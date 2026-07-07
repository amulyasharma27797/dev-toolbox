from typing import Literal

from pydantic import BaseModel, EmailStr, Field

from app.schemas.user import UserOut


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128, description="Minimum 8 characters")
    display_name: str | None = Field(default=None, max_length=100)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class AuthResponse(BaseModel):
    access_token: str = Field(description="Short-lived JWT access token")
    token_type: str = Field(default="bearer", description="Token type for Authorization header")
    user: UserOut


class AccessTokenResponse(BaseModel):
    access_token: str = Field(description="New JWT access token")
    token_type: str = Field(default="bearer")


class LogoutResponse(BaseModel):
    message: str


class AuthSuccessEnvelope(BaseModel):
    success: Literal[True] = True
    data: AuthResponse
    error: None = None
    meta: None = None


class AccessTokenSuccessEnvelope(BaseModel):
    success: Literal[True] = True
    data: AccessTokenResponse
    error: None = None
    meta: None = None


class UserSuccessEnvelope(BaseModel):
    success: Literal[True] = True
    data: UserOut
    error: None = None
    meta: None = None


class LogoutSuccessEnvelope(BaseModel):
    success: Literal[True] = True
    data: LogoutResponse
    error: None = None
    meta: None = None
