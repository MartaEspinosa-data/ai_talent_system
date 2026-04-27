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
