from __future__ import annotations

from datetime import datetime, timedelta

from jose import JWTError, jwt
from passlib.context import CryptContext

from backend.config import Settings
from backend.services.mongo_service import MongoService


pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


class AuthService:
    def __init__(self, settings: Settings, mongo_service: MongoService):
        self.settings = settings
        self.mongo_service = mongo_service

    def register_user(self, username: str, password: str, full_name: str = "") -> dict:
        existing = self.mongo_service.users.find_one({"username": username})
        if existing:
            raise ValueError("Username already exists")
        user = {
            "username": username,
            "password_hash": pwd_context.hash(password),
            "full_name": full_name,
            "created_at": datetime.utcnow(),
        }
        self.mongo_service.users.insert_one(user)
        return {"username": username, "full_name": full_name}

    def authenticate_user(self, username: str, password: str) -> dict | None:
        user = self.mongo_service.users.find_one({"username": username})
        if not user:
            return None
        if not pwd_context.verify(password, user.get("password_hash", "")):
            return None
        return user

    def create_access_token(self, subject: str) -> str:
        expire = datetime.utcnow() + timedelta(minutes=self.settings.jwt_expiration_minutes)
        payload = {"sub": subject, "exp": expire}
        return jwt.encode(payload, self.settings.jwt_secret, algorithm=self.settings.jwt_algorithm)

    def decode_token(self, token: str) -> dict | None:
        try:
            payload = jwt.decode(token, self.settings.jwt_secret, algorithms=[self.settings.jwt_algorithm])
            return payload
        except JWTError:
            return None
