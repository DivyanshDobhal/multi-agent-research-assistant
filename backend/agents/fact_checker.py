from __future__ import annotations

from dataclasses import dataclass

from backend.agents.base import BaseAgent
from backend.prompts import FACT_CHECK_PROMPT
from backend.services.citation_service import CitationService
from backend.utils.formatting import build_reference_list
from backend.utils.tracing import append_trace


@dataclass
class FactCheckerAgent(BaseAgent):
    citation_service: CitationService

    def run(self, state: dict) -> dict:
        verified_report = self.llm_client.generate(
            FACT_CHECK_PROMPT.format(
                reviewed_report=state["reviewed_report"],
                evidence="\n\n".join(state.get("raw_documents", [])) or "No evidence available.",
                sources="\n".join(state.get("citations", [])) or "No sources available.",
            )
        )
        references = build_reference_list(state.get("citations", []))
        if references:
            verified_report = f"{verified_report}\n\nReferences\n{references}"
        grounded_sections = self.citation_service.build_grounded_sections(
            verified_report,
            state.get("evidence_items", []),
        )
        traces = append_trace(
            state,
            agent=self.name,
            summary=f"Grounded the final report into {len(grounded_sections)} sections with section-level citations.",
            output_preview=verified_report,
        )
        return {
            "verified_report": verified_report,
            "grounded_sections": grounded_sections,
            "agent_traces": traces,
        }
