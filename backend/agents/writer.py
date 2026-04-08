from __future__ import annotations

from dataclasses import dataclass

from backend.agents.base import BaseAgent
from backend.prompts import WRITER_PROMPT
from backend.utils.tracing import append_trace


@dataclass
class WriterAgent(BaseAgent):
    def run(self, state: dict) -> dict:
        draft_report = self.llm_client.generate(
            WRITER_PROMPT.format(
                query=state["query"],
                mode=state.get("mode", "detailed"),
                insights="\n".join(state.get("insights", [])),
                research_summary=state.get("retrieved_context", ""),
            )
        )
        traces = append_trace(
            state,
            agent=self.name,
            summary="Composed a structured report draft from the retrieved summary and analyst insights.",
            output_preview=draft_report,
        )
        return {"draft_report": draft_report, "agent_traces": traces}
