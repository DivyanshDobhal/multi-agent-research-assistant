from __future__ import annotations

from fastapi import APIRouter, Depends, File, UploadFile

from backend.schemas import HistoryItem, HistoryResponse, UploadResponse
from backend.services.history_service import HistoryService
from backend.services.ingestion_service import IngestionService
from backend.routes.shared import get_current_user, get_settings_and_services
from backend.utils.text import chunk_text


router = APIRouter(tags=["data"])


@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...), current_user: dict = Depends(get_current_user)) -> UploadResponse:
    settings, _, _ = get_settings_and_services()
    ingestion_service = IngestionService(settings.uploads_dir)
    result = await ingestion_service.save_upload(file)
    chunk_count = len(
        chunk_text(
            result["content"],
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
        )
    )
    return UploadResponse(
        filename=result["filename"],
        stored_path=result["stored_path"],
        chunks_indexed=chunk_count,
        detected_title=result["detected_title"],
    )


@router.get("/history", response_model=HistoryResponse)
def get_history(current_user: dict = Depends(get_current_user)) -> HistoryResponse:
    settings, _, _ = get_settings_and_services()
    history_service = HistoryService(settings.history_file)
    items = [HistoryItem(**item) for item in history_service.list_items(limit=20)]
    return HistoryResponse(items=items)
