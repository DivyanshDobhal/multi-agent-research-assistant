from __future__ import annotations

from datetime import datetime
from io import BytesIO

from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


class ReportService:
    def __init__(self, reports_collection):
        self.reports_collection = reports_collection

    def save_report(self, username: str, payload: dict) -> None:
        record = dict(payload)
        record["username"] = username
        if "created_at" not in record:
            record["created_at"] = datetime.utcnow()
        self.reports_collection.update_one(
            {"username": username, "run_id": payload["run_id"]},
            {"$set": record},
            upsert=True,
        )

    def list_reports(self, username: str, limit: int = 20) -> list[dict]:
        return list(self.reports_collection.find({"username": username}, {"_id": 0}).sort("created_at", -1).limit(limit))

    def get_report(self, username: str, run_id: str) -> dict | None:
        return self.reports_collection.find_one({"username": username, "run_id": run_id}, {"_id": 0})

    def build_pdf(self, report: dict) -> bytes:
        buffer = BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=letter)
        text = pdf.beginText(40, 750)
        text.setLeading(16)
        for line in report.get("verified_report", "").splitlines():
            if text.getY() < 60:
                pdf.drawText(text)
                pdf.showPage()
                text = pdf.beginText(40, 750)
                text.setLeading(16)
            text.textLine(line[:110])
        pdf.drawText(text)
        pdf.save()
        buffer.seek(0)
        return buffer.read()

    def build_docx(self, report: dict) -> bytes:
        document = Document()
        document.add_heading(report.get("query", "Research Report"), level=1)
        for line in report.get("verified_report", "").splitlines():
            document.add_paragraph(line)
        buffer = BytesIO()
        document.save(buffer)
        buffer.seek(0)
        return buffer.read()
