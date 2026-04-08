from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    query: str = Field(..., min_length=3, description="Research question from the user.")
    mode: str = Field(default="detailed", description="Report style: short or detailed.")


class CitationRecord(BaseModel):
    source: str
    excerpt: str


class GroundedSection(BaseModel):
    title: str
    content: str
    citations: list[CitationRecord]


class AgentTrace(BaseModel):
    agent: str
    summary: str
    output_preview: str


class QueryResponse(BaseModel):
    run_id: str
    query: str
    mode: str
    verified_report: str
    citations: list[str]
    insights: list[str]
    grounded_sections: list[GroundedSection]
    agent_traces: list[AgentTrace]
    web_results: list[dict]
    created_at: datetime


class UserRegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=128)
    full_name: str = Field(default="", max_length=100)


class UserLoginRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=128)


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str
    full_name: str = ""


class UserProfileResponse(BaseModel):
    username: str
    full_name: str = ""


class SavedReportItem(BaseModel):
    run_id: str
    query: str
    mode: str
    verified_report: str
    citations: list[str]
    created_at: datetime


class SavedReportsResponse(BaseModel):
    items: list[SavedReportItem]


class UploadResponse(BaseModel):
    filename: str
    stored_path: str
    chunks_indexed: int
    detected_title: str


class HistoryItem(BaseModel):
    run_id: str
    query: str
    mode: str
    created_at: datetime
    citations: list[str]
    summary: str


class HistoryResponse(BaseModel):
    items: list[HistoryItem]
