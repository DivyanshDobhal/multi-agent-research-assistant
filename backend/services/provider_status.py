from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from openai import OpenAI

from backend.config import Settings


@dataclass
class ProviderStatusService:
    settings: Settings

    _cached_status: dict | None = None
    _cached_until: datetime | None = None
    base_url: str = "https://generativelanguage.googleapis.com/v1beta/openai/"

    def get_gemini_status(self) -> dict:
        now = datetime.utcnow()
        if self._cached_status and self._cached_until and now < self._cached_until:
            return self._cached_status

        api_key = self.settings.gemini_api_key or self.settings.openai_api_key
        if not api_key:
            status = {
                "configured": False,
                "verified": False,
                "message": "Gemini not configured",
                "model": self.settings.gemini_model,
            }
            self._set_cache(status)
            return status

        try:
            client = OpenAI(api_key=api_key, base_url=self.base_url, timeout=8.0)
            client.models.list()
            status = {
                "configured": True,
                "verified": True,
                "message": "Gemini verified",
                "model": self.settings.gemini_model,
            }
        except Exception:
            status = {
                "configured": True,
                "verified": False,
                "message": "Gemini key invalid or unreachable",
                "model": self.settings.gemini_model,
            }

        self._set_cache(status)
        return status

    def get_web_search_status(self) -> dict:
        if self.settings.tavily_api_key:
            return {"enabled": True, "provider": "Tavily", "message": "Live web search enabled via Tavily"}
        if self.settings.serpapi_api_key:
            return {"enabled": True, "provider": "SerpAPI", "message": "Live web search enabled via SerpAPI"}
        return {"enabled": True, "provider": "Wikipedia", "message": "Basic live web search enabled via Wikipedia"}

    def _set_cache(self, status: dict) -> None:
        self._cached_status = status
        self._cached_until = datetime.utcnow() + timedelta(minutes=2)
