from __future__ import annotations

from dataclasses import dataclass

from backend.llm.client import LLMClient


@dataclass
class BaseAgent:
    name: str
    llm_client: LLMClient

    def run(self, state: dict) -> dict:
        raise NotImplementedError

