from __future__ import annotations

from typing import Literal, TypedDict


ReportMode = Literal["short", "detailed"]


class ResearchState(TypedDict, total=False):
    query: str
    mode: ReportMode
    run_id: str
    raw_documents: list[str]
    evidence_items: list[dict]
    retrieved_context: str
    insights: list[str]
    draft_report: str
    reviewed_report: str
    verified_report: str
    citations: list[str]
    grounded_sections: list[dict]
    web_results: list[dict]
    agent_traces: list[dict]
