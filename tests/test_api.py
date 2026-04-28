"""
Tests for the FastAPI endpoints.
Uses TestClient for synchronous API testing.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from io import BytesIO

from backend.main import app
from backend.schemas import AnalysisResult


client = TestClient(app)


# ─── Health Endpoint ────────────────────────────────────────────────────


class TestHealthEndpoint:
    """Tests for GET /health."""

    def test_health_returns_200(self):
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_response_structure(self):
        response = client.get("/health")
        data = response.json()
        assert "status" in data
        assert "ai_mode" in data
        assert "version" in data

    def test_health_status_is_healthy(self):
        response = client.get("/health")
        assert response.json()["status"] == "healthy"

    def test_health_version_format(self):
        response = client.get("/health")
        version = response.json()["version"]
        # Version should follow semver pattern
        parts = version.split(".")
        assert len(parts) == 3

    def test_health_ai_mode_is_valid(self):
        response = client.get("/health")
        mode = response.json()["ai_mode"]
        assert mode in ("enabled", "demo")


# ─── History Endpoint ───────────────────────────────────────────────────


class TestHistoryEndpoint:
    """Tests for GET /history."""

    def test_history_returns_200(self):
        response = client.get("/history")
        assert response.status_code == 200

    def test_history_response_structure(self):
        response = client.get("/history")
        data = response.json()
        assert "success" in data
        assert "items" in data
        assert "total" in data

    def test_history_items_is_list(self):
        response = client.get("/history")
        assert isinstance(response.json()["items"], list)

    def test_history_accepts_limit_param(self):
        response = client.get("/history?limit=5")
        assert response.status_code == 200


# ─── Analyze Endpoint ──────────────────────────────────────────────────


class TestAnalyzeEndpoint:
    """Tests for POST /analyze."""

    def test_analyze_rejects_non_pdf(self):
        """Non-PDF files should be rejected with 415."""
        response = client.post(
            "/analyze",
            files={"cv_file": ("resume.txt", b"some text", "text/plain")},
            data={"job_description": "Senior Python Developer with 5+ years experience"},
        )
        assert response.status_code == 415

    def test_analyze_rejects_short_job_description(self):
        """Job descriptions under 20 chars should be rejected."""
        # Create a minimal valid PDF
        pdf_bytes = _create_minimal_pdf("John Doe\nPython Developer")
        response = client.post(
            "/analyze",
            files={"cv_file": ("resume.pdf", pdf_bytes, "application/pdf")},
            data={"job_description": "too short"},
        )
        assert response.status_code == 422

    @patch("backend.main.process_candidate")
    def test_analyze_returns_result_on_success(self, mock_process):
        """Successful analysis should return a valid result."""
        mock_result = AnalysisResult(
            candidate_name="Jane Smith",
            job_title="Data Engineer",
            score=8,
            summary="Strong candidate with relevant experience.",
            strengths=["Python expert", "SQL proficiency", "Cloud experience"],
            weaknesses=["Limited leadership experience"],
            interview_questions=["Tell me about your data pipeline experience."],
            recommendation="YES",
        )
        mock_process.return_value = (mock_result, "demo", [])

        pdf_bytes = _create_minimal_pdf("Jane Smith\nData Engineer\nPython, SQL, AWS")
        response = client.post(
            "/analyze",
            files={"cv_file": ("resume.pdf", pdf_bytes, "application/pdf")},
            data={"job_description": "Data Engineer with 3+ years of Python and SQL experience"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["result"]["candidate_name"] == "Jane Smith"
        assert data["result"]["score"] == 8


# ─── Analysis Detail Endpoint ──────────────────────────────────────────


class TestAnalysisDetailEndpoint:
    """Tests for GET /analyze/{id}."""

    def test_detail_not_found_returns_404(self):
        """Non-existent analysis ID should return 404."""
        response = client.get("/analyze/999999")
        assert response.status_code == 404

    @patch("backend.main.get_analysis_by_id")
    def test_detail_returns_analysis(self, mock_get):
        """Valid ID should return the full analysis."""
        mock_get.return_value = {
            "id": 1,
            "candidate_name": "Test User",
            "job_title": "Engineer",
            "score": 7,
            "recommendation": "YES",
            "created_at": "2026-04-27 12:00:00",
            "result": {
                "candidate_name": "Test User",
                "job_title": "Engineer",
                "score": 7,
                "summary": "Good candidate.",
                "strengths": ["Python"],
                "weaknesses": ["None"],
                "interview_questions": ["Q1"],
                "recommendation": "YES",
            },
        }

        response = client.get("/analyze/1")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["candidate_name"] == "Test User"


# ─── Helpers ────────────────────────────────────────────────────────────


def _create_minimal_pdf(text: str) -> bytes:
    """Create a minimal valid PDF with the given text content."""
    from pypdf import PdfWriter
    from pypdf._page import PageObject
    from pypdf.generic import (
        ArrayObject,
        DictionaryObject,
        NameObject,
        NumberObject,
        TextStringObject,
        StreamObject,
    )

    writer = PdfWriter()

    # Build a minimal page with text
    content = f"BT /F1 12 Tf 100 700 Td ({text}) Tj ET"
    content_bytes = content.encode("latin-1")

    stream = StreamObject()
    stream.set_data(content_bytes)

    font_dict = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )

    resources = DictionaryObject(
        {
            NameObject("/Font"): DictionaryObject(
                {NameObject("/F1"): font_dict}
            )
        }
    )

    page = PageObject.create_blank_page(width=612, height=792)
    page[NameObject("/Resources")] = resources
    page[NameObject("/Contents")] = writer._add_object(stream)

    writer.add_page(page)

    buffer = BytesIO()
    writer.write(buffer)
    buffer.seek(0)
    return buffer.read()
