from __future__ import annotations

from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


load_dotenv()


class Settings(BaseSettings):
    gemini_api_key: Optional[str] = Field(default=None, alias="GEMINI_API_KEY")
    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")
    gemini_model: str = Field(default="gemini-2.5-flash", alias="GEMINI_MODEL")
    gemini_embedding_model: str = Field(default="gemini-embedding-001", alias="GEMINI_EMBEDDING_MODEL")
    mongodb_uri: Optional[str] = Field(default=None, alias="MONGODB_URI")
    mongodb_database: str = Field(default="multi_agent_research", alias="MONGODB_DATABASE")
    jwt_secret: str = Field(default="change-me-local-secret", alias="JWT_SECRET")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_expiration_minutes: int = Field(default=720, alias="JWT_EXPIRATION_MINUTES")
    openai_model: str = Field(default="gpt-4o-mini", alias="OPENAI_MODEL")
    research_data_dir: Path = Field(default=Path("data"), alias="RESEARCH_DATA_DIR")
    uploads_dir: Path = Field(default=Path("data/uploads"), alias="UPLOADS_DIR")
    history_file: Path = Field(default=Path("data/history/query_history.json"), alias="HISTORY_FILE")
    top_k_documents: int = Field(default=5, alias="TOP_K_DOCUMENTS")
    chunk_size: int = Field(default=900, alias="CHUNK_SIZE")
    chunk_overlap: int = Field(default=140, alias="CHUNK_OVERLAP")
    frontend_origin: str = Field(default="http://localhost:3000", alias="FRONTEND_ORIGIN")
    tavily_api_key: Optional[str] = Field(default=None, alias="TAVILY_API_KEY")
    serpapi_api_key: Optional[str] = Field(default=None, alias="SERPAPI_API_KEY")

    model_config = SettingsConfigDict(
        populate_by_name=True,
        env_file=".env",
        env_file_encoding="utf-8",
    )


def get_settings() -> Settings:
    settings = Settings()
    if settings.gemini_api_key:
        settings.gemini_api_key = settings.gemini_api_key.strip().strip("<>").strip()
    if settings.openai_api_key:
        settings.openai_api_key = settings.openai_api_key.strip().strip("<>").strip()
    if settings.mongodb_uri:
        settings.mongodb_uri = settings.mongodb_uri.strip().strip("<>").strip()
    settings.research_data_dir.mkdir(parents=True, exist_ok=True)
    settings.uploads_dir.mkdir(parents=True, exist_ok=True)
    settings.history_file.parent.mkdir(parents=True, exist_ok=True)
    return settings
