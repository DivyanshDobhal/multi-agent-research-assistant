from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response

from backend.routes.shared import get_current_user, get_settings_and_services
from backend.schemas import SavedReportItem, SavedReportsResponse
from backend.services.report_service import ReportService


router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("", response_model=SavedReportsResponse)
def list_reports(current_user: dict = Depends(get_current_user)) -> SavedReportsResponse:
    _, mongo_service, _ = get_settings_and_services()
    report_service = ReportService(mongo_service.reports)
    items = [SavedReportItem(**item) for item in report_service.list_reports(current_user["username"])]
    return SavedReportsResponse(items=items)


@router.get("/{run_id}/download/pdf")
def download_pdf(run_id: str, current_user: dict = Depends(get_current_user)) -> Response:
    _, mongo_service, _ = get_settings_and_services()
    report_service = ReportService(mongo_service.reports)
    report = report_service.get_report(current_user["username"], run_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    content = report_service.build_pdf(report)
    return Response(
        content=content,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{run_id}.pdf"'},
    )


@router.get("/{run_id}/download/docx")
def download_docx(run_id: str, current_user: dict = Depends(get_current_user)) -> Response:
    _, mongo_service, _ = get_settings_and_services()
    report_service = ReportService(mongo_service.reports)
    report = report_service.get_report(current_user["username"], run_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    content = report_service.build_docx(report)
    return Response(
        content=content,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f'attachment; filename="{run_id}.docx"'},
    )
