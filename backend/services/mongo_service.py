from __future__ import annotations

from pymongo import MongoClient

from backend.config import Settings


class MongoService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = MongoClient(settings.mongodb_uri) if settings.mongodb_uri else None
        self.db = self.client[settings.mongodb_database] if self.client is not None else None

    def ping(self) -> bool:
        if self.db is None:
            return False
        try:
            self.db.command("ping")
            return True
        except Exception:
            return False

    @property
    def users(self):
        return self.db["users"]

    @property
    def reports(self):
        return self.db["reports"]
