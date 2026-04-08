from __future__ import annotations

from dataclasses import dataclass

from backend.agents.base import BaseAgent
from backend.prompts import REVIEWER_PROMPT
from backend.utils.tracing import append_trace


@dataclass
class ReviewerAgent(BaseAgent):
    def run(self, state: dict) -> dict:
        reviewed_report = self.llm_client.generate(
            REVIEWER_PROMPT.format(draft_report=state["draft_report"])
        )
        traces = append_trace(
            state,
            agent=self.name,
            summary="Reviewed the draft for clarity, repetition, and readability.",
            output_preview=reviewed_report,
        )
        return {"reviewed_report": reviewed_report, "agent_traces": traces}
