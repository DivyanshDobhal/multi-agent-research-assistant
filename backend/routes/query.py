from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from fastapi import APIRouter, Depends

from backend.orchestrator.graph import build_graph
from backend.schemas import QueryRequest, QueryResponse
from backend.services.history_service import HistoryService
from backend.services.report_service import ReportService
from backend.routes.shared import get_current_user, get_settings_and_services


router = APIRouter(tags=["query"])


@router.post("/query", response_model=QueryResponse)
def run_query(payload: QueryRequest, current_user: dict = Depends(get_current_user)) -> QueryResponse:
    settings, mongo_service, _ = get_settings_and_services()
    graph = build_graph(settings)
    created_at = datetime.utcnow()
    run_id = uuid4().hex[:12]
    result = graph.invoke({"query": payload.query, "mode": payload.mode, "run_id": run_id, "agent_traces": []})

    response = QueryResponse(
        run_id=run_id,
        query=payload.query,
        mode=payload.mode,
        verified_report=result["verified_report"],
        citations=result.get("citations", []),
        insights=result.get("insights", []),
        grounded_sections=result.get("grounded_sections", []),
        agent_traces=result.get("agent_traces", []),
        web_results=result.get("web_results", []),
        created_at=created_at,
    )
    history_service = HistoryService(settings.history_file)
    history_service.append(
        {
            "run_id": run_id,
            "query": payload.query,
            "mode": payload.mode,
            "created_at": created_at.isoformat(),
            "citations": response.citations,
            "summary": response.verified_report[:320],
        }
    )
    report_service = ReportService(mongo_service.reports)
    report_service.save_report(
        current_user["username"],
        {
            "run_id": run_id,
            "query": payload.query,
            "mode": payload.mode,
            "verified_report": response.verified_report,
            "citations": response.citations,
            "created_at": created_at,
        },
    )
    return response
