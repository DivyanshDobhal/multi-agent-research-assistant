from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import quote

import requests

from backend.config import Settings
from backend.utils.text import normalize_whitespace


@dataclass
class WebSearchService:
    settings: Settings
    user_agent: str = "MultiAgentResearchAssistant/1.0 (local demo app; contact: local-user)"

    def search(self, query: str, max_results: int = 3) -> list[dict]:
        if self.settings.tavily_api_key:
            return self._tavily_search(query, max_results=max_results)
        if self.settings.serpapi_api_key:
            return self._serpapi_search(query, max_results=max_results)
        return self._wikipedia_search(query, max_results=max_results)

    def _tavily_search(self, query: str, max_results: int) -> list[dict]:
        try:
            response = requests.post(
                "https://api.tavily.com/search",
                json={
                    "api_key": self.settings.tavily_api_key,
                    "query": query,
                    "max_results": max_results,
                    "search_depth": "basic",
                },
                timeout=15,
                headers={"User-Agent": self.user_agent},
            )
            response.raise_for_status()
            payload = response.json()
        except Exception:
            return []

        results = []
        for item in payload.get("results", [])[:max_results]:
            results.append(
                {
                    "title": item.get("title", "Web result"),
                    "url": item.get("url", ""),
                    "content": normalize_whitespace(item.get("content", "")),
                    "source": item.get("url", "web"),
                    "type": "web",
                }
            )
        return results

    def _serpapi_search(self, query: str, max_results: int) -> list[dict]:
        try:
            response = requests.get(
                "https://serpapi.com/search.json",
                params={
                    "q": query,
                    "api_key": self.settings.serpapi_api_key,
                    "engine": "google",
                    "num": max_results,
                },
                timeout=15,
                headers={"User-Agent": self.user_agent},
            )
            response.raise_for_status()
            payload = response.json()
        except Exception:
            return []

        results = []
        for item in payload.get("organic_results", [])[:max_results]:
            snippet = normalize_whitespace(item.get("snippet", ""))
            results.append(
                {
                    "title": item.get("title", "Web result"),
                    "url": item.get("link", ""),
                    "content": snippet,
                    "source": item.get("link", "web"),
                    "type": "web",
                }
            )
        return results

    def _wikipedia_search(self, query: str, max_results: int) -> list[dict]:
        try:
            response = requests.get(
                "https://en.wikipedia.org/w/api.php",
                params={
                    "action": "query",
                    "list": "search",
                    "srsearch": query,
                    "format": "json",
                    "srlimit": max_results,
                },
                timeout=15,
                headers={"User-Agent": self.user_agent},
            )
            response.raise_for_status()
            payload = response.json()
        except Exception:
            return []

        results = []
        for item in payload.get("query", {}).get("search", [])[:max_results]:
            title = item.get("title", "Wikipedia result")
            summary = self._wikipedia_summary(title)
            snippet = summary or normalize_whitespace(item.get("snippet", "").replace("<span class=\"searchmatch\">", "").replace("</span>", ""))
            page_url = f"https://en.wikipedia.org/wiki/{quote(title.replace(' ', '_'))}"
            results.append(
                {
                    "title": title,
                    "url": page_url,
                    "content": snippet,
                    "source": page_url,
                    "type": "web",
                }
            )
        return results

    def _wikipedia_summary(self, title: str) -> str:
        try:
            response = requests.get(
                f"https://en.wikipedia.org/api/rest_v1/page/summary/{quote(title)}",
                timeout=15,
                headers={"accept": "application/json", "User-Agent": self.user_agent},
            )
            response.raise_for_status()
            payload = response.json()
            return normalize_whitespace(payload.get("extract", ""))
        except Exception:
            return ""
