"""
Pydantic schemas for API request/response models.
Provides typed contracts between frontend and backend.
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class AnalysisResult(BaseModel):
    """Structured result from candidate analysis."""

    candidate_name: str = Field(description="Extracted or inferred candidate name")
    job_title: str = Field(description="Job title from the description")
    score: int = Field(ge=1, le=10, description="Compatibility score 1-10")
    summary: str = Field(description="Executive summary of the analysis")
    strengths: list[str] = Field(description="Top strengths matching the role")
    weaknesses: list[str] = Field(description="Gaps or areas of concern")
    interview_questions: list[str] = Field(description="Tailored interview questions")
    recommendation: str = Field(description="Hire recommendation: STRONG YES / YES / MAYBE / NO")
    confidence_score: int = Field(default=85, ge=0, le=100, description="AI confidence in the analysis 0-100")
    risk_level: str = Field(default="Low", description="Inferred hiring risk: Low / Medium / High")


class AnalysisResponse(BaseModel):
    """API response wrapper for analysis results."""

    success: bool
    result: Optional[AnalysisResult] = None
    error: Optional[str] = None
    mode: str = Field(description="'ai' for real analysis, 'demo' for mock")
    rag_sources: list[str] = Field(
        default=[],
        description="Knowledge base sources used in the analysis",
    )


class HistoryItem(BaseModel):
    """A single past analysis record."""

    id: int
    candidate_name: str
    job_title: str
    score: int
    recommendation: str
    created_at: str


class HistoryResponse(BaseModel):
    """API response wrapper for history."""

    success: bool
    items: list[HistoryItem] = []
    total: int = 0


class AnalysisDetailResponse(BaseModel):
    """API response for a single analysis detail view."""

    success: bool
    id: int
    candidate_name: str
    job_title: str
    score: int
    recommendation: str
    result: AnalysisResult
    created_at: str


# ─── Knowledge Base Schemas ─────────────────────────────────────────────


class KnowledgeBaseStats(BaseModel):
    """Statistics about the knowledge base."""

    count: int = 0
    sources: dict[str, int] = {}
    types: dict[str, int] = {}
    status: str = "unknown"


class KnowledgeUploadResponse(BaseModel):
    """Response after uploading a document to the knowledge base."""

    success: bool
    source: str = ""
    format: str = ""
    sections_found: int = 0
    chunks_stored: int = 0
    doc_type: str = ""
    error: Optional[str] = None


class KnowledgeSearchResult(BaseModel):
    """A single search result from the knowledge base."""

    content_preview: str
    metadata: dict = {}
    relevance_score: float = 0.0


class KnowledgeSearchResponse(BaseModel):
    """Response for knowledge base search queries."""

    success: bool
    results: list[KnowledgeSearchResult] = []
    query: str = ""


class KnowledgeDeleteResponse(BaseModel):
    """Response after deleting documents from the knowledge base."""

    success: bool
    deleted_count: int = 0
    source: str = ""
    error: Optional[str] = None
