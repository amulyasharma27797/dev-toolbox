from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.core.config import settings
from app.core.responses import ErrorEnvelope, error_response, success_response
from app.core.security import AUTH_COOKIE_PATH, REFRESH_COOKIE_NAME
from app.models.user import User
from app.schemas.auth import (
    AccessTokenSuccessEnvelope,
    AuthResponse,
    AuthSuccessEnvelope,
    LoginRequest,
    LogoutSuccessEnvelope,
    RegisterRequest,
    UserSuccessEnvelope,
)
from app.schemas.user import UserOut
from app.services.auth_service import AuthError, AuthService

router = APIRouter()

_AUTH_ERROR_RESPONSES = {
    401: {"model": ErrorEnvelope, "description": "Invalid or missing credentials"},
    403: {"model": ErrorEnvelope, "description": "Account is inactive"},
    409: {"model": ErrorEnvelope, "description": "Email already registered"},
    422: {"model": ErrorEnvelope, "description": "Request validation failed"},
}


def _client_ip(request: Request) -> str | None:
    if request.client is None:
        return None
    return request.client.host


def _set_refresh_cookie(response: JSONResponse, refresh_token: str) -> None:
    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=refresh_token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        max_age=settings.jwt_refresh_expire_days * 86400,
        path=AUTH_COOKIE_PATH,
    )


def _clear_refresh_cookie(response: JSONResponse) -> None:
    response.delete_cookie(key=REFRESH_COOKIE_NAME, path=AUTH_COOKIE_PATH)


@router.post(
    "/register",
    summary="Register a new user",
    description=(
        "Creates a user account and returns a JWT access token. "
        "Also sets an httpOnly `refresh_token` cookie for session refresh."
    ),
    response_model=AuthSuccessEnvelope,
    status_code=201,
    responses=_AUTH_ERROR_RESPONSES,
)
def register(
    body: RegisterRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> JSONResponse:
    service = AuthService(db)
    try:
        access_token, refresh_token, user = service.register(
            email=body.email,
            password=body.password,
            display_name=body.display_name,
            user_agent=request.headers.get("user-agent"),
            ip_address=_client_ip(request),
        )
    except AuthError as exc:
        return error_response(code=exc.code, message=exc.message, status_code=exc.status_code)

    payload = AuthResponse(
        access_token=access_token,
        user=UserOut.model_validate(user),
    ).model_dump(mode="json")
    response = success_response(payload, status_code=201)
    _set_refresh_cookie(response, refresh_token)
    return response


@router.post(
    "/login",
    summary="Log in",
    description=(
        "Validates email and password, returns a JWT access token, "
        "and sets an httpOnly `refresh_token` cookie."
    ),
    response_model=AuthSuccessEnvelope,
    responses=_AUTH_ERROR_RESPONSES,
)
def login(
    body: LoginRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> JSONResponse:
    service = AuthService(db)
    try:
        access_token, refresh_token, user = service.login(
            email=body.email,
            password=body.password,
            user_agent=request.headers.get("user-agent"),
            ip_address=_client_ip(request),
        )
    except AuthError as exc:
        return error_response(code=exc.code, message=exc.message, status_code=exc.status_code)

    payload = AuthResponse(
        access_token=access_token,
        user=UserOut.model_validate(user),
    ).model_dump(mode="json")
    response = success_response(payload)
    _set_refresh_cookie(response, refresh_token)
    return response


@router.post(
    "/logout",
    summary="Log out",
    description=(
        "Revokes the current refresh session and clears the refresh cookie. "
        "Requires a valid Bearer access token."
    ),
    response_model=LogoutSuccessEnvelope,
    responses=_AUTH_ERROR_RESPONSES,
)
def logout(
    request: Request,
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
) -> JSONResponse:
    refresh_token = request.cookies.get(REFRESH_COOKIE_NAME)
    AuthService(db).logout(refresh_token)
    response = success_response({"message": "Logged out"})
    _clear_refresh_cookie(response)
    return response


@router.post(
    "/refresh",
    summary="Refresh access token",
    description=(
        "Uses the httpOnly `refresh_token` cookie to issue a new access token "
        "and rotate the refresh session. No Bearer token required."
    ),
    response_model=AccessTokenSuccessEnvelope,
    responses={
        401: {"model": ErrorEnvelope, "description": "Missing, invalid, or expired refresh token"},
    },
)
def refresh_tokens(
    request: Request,
    db: Session = Depends(get_db),
) -> JSONResponse:
    refresh_token = request.cookies.get(REFRESH_COOKIE_NAME)
    if not refresh_token:
        return error_response(
            code="missing_refresh_token",
            message="Refresh token cookie is required",
            status_code=401,
        )

    service = AuthService(db)
    try:
        access_token, new_refresh_token = service.refresh(refresh_token)
    except AuthError as exc:
        response = error_response(code=exc.code, message=exc.message, status_code=exc.status_code)
        _clear_refresh_cookie(response)
        return response

    response = success_response({"access_token": access_token, "token_type": "bearer"})
    _set_refresh_cookie(response, new_refresh_token)
    return response


@router.get(
    "/me",
    summary="Get current user profile",
    description="Returns the authenticated user's profile. Requires a valid Bearer access token.",
    response_model=UserSuccessEnvelope,
    responses=_AUTH_ERROR_RESPONSES,
)
def me(current_user: User = Depends(get_current_user)) -> JSONResponse:
    return success_response(UserOut.model_validate(current_user).model_dump(mode="json"))
