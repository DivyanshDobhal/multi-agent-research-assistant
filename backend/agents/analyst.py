from __future__ import annotations

from dataclasses import dataclass

from backend.agents.base import BaseAgent
from backend.prompts import ANALYST_PROMPT
from backend.utils.tracing import append_trace


@dataclass
class AnalystAgent(BaseAgent):
    def run(self, state: dict) -> dict:
        analysis = self.llm_client.generate(
            ANALYST_PROMPT.format(
                query=state["query"],
                research_summary=state["retrieved_context"],
            )
        )
        insights = [line.strip("- ").strip() for line in analysis.splitlines() if line.strip()]
        traces = append_trace(
            state,
            agent=self.name,
            summary=f"Extracted {len(insights)} insight candidates from the research summary.",
            output_preview="\n".join(insights[:4]),
        )
        return {"insights": insights, "agent_traces": traces}
