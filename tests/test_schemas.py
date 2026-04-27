"""
Tests for Pydantic schemas — validation and constraints.
"""

import pytest
from pydantic import ValidationError
from backend.schemas import AnalysisResult, AnalysisResponse, HistoryItem


class TestAnalysisResultSchema:
    """Tests for the AnalysisResult model."""

    def test_valid_result(self):
        result = AnalysisResult(
            candidate_name="Test",
            job_title="Dev",
            score=7,
            summary="Good",
            strengths=["A"],
            weaknesses=["B"],
            interview_questions=["Q1"],
            recommendation="YES",
        )
        assert result.score == 7

    def test_score_minimum_boundary(self):
        """Score below 1 should fail validation."""
        with pytest.raises(ValidationError):
            AnalysisResult(
                candidate_name="Test",
                job_title="Dev",
                score=0,
                summary="Bad",
                strengths=[],
                weaknesses=[],
                interview_questions=[],
                recommendation="NO",
            )

    def test_score_maximum_boundary(self):
        """Score above 10 should fail validation."""
        with pytest.raises(ValidationError):
            AnalysisResult(
                candidate_name="Test",
                job_title="Dev",
                score=11,
                summary="Bad",
                strengths=[],
                weaknesses=[],
                interview_questions=[],
                recommendation="NO",
            )

    def test_score_edge_values_valid(self):
        """Scores 1 and 10 should be valid."""
        for score in (1, 10):
            result = AnalysisResult(
                candidate_name="Test",
                job_title="Dev",
                score=score,
                summary="Ok",
                strengths=[],
                weaknesses=[],
                interview_questions=[],
                recommendation="MAYBE",
            )
            assert result.score == score


class TestAnalysisResponse:
    """Tests for the AnalysisResponse wrapper."""

    def test_success_response(self):
        result = AnalysisResult(
            candidate_name="Test",
            job_title="Dev",
            score=5,
            summary="Ok",
            strengths=[],
            weaknesses=[],
            interview_questions=[],
            recommendation="MAYBE",
        )
        resp = AnalysisResponse(success=True, result=result, mode="demo")
        assert resp.success is True
        assert resp.result is not None

    def test_error_response(self):
        resp = AnalysisResponse(success=False, error="Something broke", mode="error")
        assert resp.success is False
        assert resp.error == "Something broke"


class TestHistoryItem:
    """Tests for the HistoryItem model."""

    def test_valid_history_item(self):
        item = HistoryItem(
            id=1,
            candidate_name="Test",
            job_title="Dev",
            score=8,
            recommendation="YES",
            created_at="2026-04-27 12:00:00",
        )
        assert item.id == 1
