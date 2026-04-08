from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.config import get_settings
from backend.routes.auth import router as auth_router
from backend.routes.data import router as data_router
from backend.routes.query import router as query_router
from backend.routes.reports import router as reports_router
from backend.services.provider_status import ProviderStatusService
from backend.services.mongo_service import MongoService


settings = get_settings()
provider_status_service = ProviderStatusService(settings)
frontend_dir = Path(__file__).resolve().parent.parent / "frontend"

app = FastAPI(
    title="Multi-Agent Research Assistant API",
    version="1.0.0",
    description="FastAPI backend for orchestrating a multi-agent research workflow.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(query_router)
app.include_router(data_router)
app.include_router(reports_router)

if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")


@app.get("/health")
def health() -> dict[str, object]:
    gemini_status = provider_status_service.get_gemini_status()
    web_search_status = provider_status_service.get_web_search_status()
    mongo_service = MongoService(settings)
    return {
        "status": "ok",
        "gemini_connected": bool(settings.gemini_api_key or settings.openai_api_key),
        "gemini_verified": gemini_status["verified"],
        "gemini_message": gemini_status["message"],
        "gemini_model": gemini_status["model"],
        "mongo_connected": mongo_service.ping(),
        "mongo_database": settings.mongodb_database,
        "web_search_enabled": web_search_status["enabled"],
        "web_search_provider": web_search_status["provider"],
        "web_search_message": web_search_status["message"],
    }


@app.get("/")
def index() -> FileResponse:
    return FileResponse(frontend_dir / "index.html")


@app.get("/app")
def app_shell() -> FileResponse:
    return FileResponse(frontend_dir / "app.html")


@app.get("/login")
def login_shell() -> FileResponse:
    return FileResponse(frontend_dir / "app.html")
