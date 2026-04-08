from __future__ import annotations

from typing import Optional

from fastapi import Header, HTTPException

from backend.config import get_settings
from backend.services.auth_service import AuthService
from backend.services.mongo_service import MongoService


def get_settings_and_services():
    settings = get_settings()
    mongo_service = MongoService(settings)
    auth_service = AuthService(settings, mongo_service)
    return settings, mongo_service, auth_service


def get_current_user(authorization: Optional[str] = Header(default=None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authentication required")
    token = authorization.split(" ", 1)[1]
    _, mongo_service, auth_service = get_settings_and_services()
    payload = auth_service.decode_token(token)
    if not payload or "sub" not in payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = mongo_service.users.find_one({"username": payload["sub"]}, {"_id": 0, "password_hash": 0})
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user
