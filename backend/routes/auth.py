from __future__ import annotations

from fastapi import APIRouter, HTTPException

from backend.routes.shared import get_settings_and_services
from backend.schemas import AuthResponse, UserLoginRequest, UserRegisterRequest


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=AuthResponse)
def register(payload: UserRegisterRequest) -> AuthResponse:
    _, _, auth_service = get_settings_and_services()
    try:
        user = auth_service.register_user(payload.username, payload.password, payload.full_name)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    token = auth_service.create_access_token(payload.username)
    return AuthResponse(access_token=token, username=user["username"], full_name=user.get("full_name", ""))


@router.post("/login", response_model=AuthResponse)
def login(payload: UserLoginRequest) -> AuthResponse:
    _, _, auth_service = get_settings_and_services()
    user = auth_service.authenticate_user(payload.username, payload.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    token = auth_service.create_access_token(payload.username)
    return AuthResponse(access_token=token, username=user["username"], full_name=user.get("full_name", ""))
