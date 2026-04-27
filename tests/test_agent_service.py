"""
Tests for the Agent Service — demo result generation.
"""

from backend.services.agent_service import _generate_demo_result


class TestDemoResultGeneration:
    """Tests for the demo/mock result generator."""

    def test_demo_result_has_required_fields(self):
        result = _generate_demo_result("John Doe\nPython Developer", "Senior Engineer")
        assert result.candidate_name
        assert result.job_title
        assert result.summary
        assert result.strengths
        assert result.weaknesses
        assert result.interview_questions
        assert result.recommendation

    def test_demo_result_score_range(self):
        result = _generate_demo_result("Test CV", "Test Job")
        assert 1 <= result.score <= 10

    def test_demo_result_extracts_name_from_cv(self):
        result = _generate_demo_result("Maria Garcia\nSoftware Engineer", "Backend Dev")
        assert result.candidate_name == "Maria Garcia"

    def test_demo_result_extracts_job_title(self):
        result = _generate_demo_result("Test CV", "Data Scientist at Google")
        assert result.job_title == "Data Scientist at Google"

    def test_demo_result_has_five_strengths(self):
        result = _generate_demo_result("Test CV", "Test Job")
        assert len(result.strengths) == 5

    def test_demo_result_has_five_questions(self):
        result = _generate_demo_result("Test CV", "Test Job")
        assert len(result.interview_questions) == 5

    def test_demo_result_recommendation_is_valid(self):
        result = _generate_demo_result("Test CV", "Test Job")
        assert result.recommendation in ("STRONG YES", "YES", "MAYBE", "NO")

    def test_demo_result_long_name_fallback(self):
        """Very long first lines should fall back to 'Demo Candidate'."""
        long_line = "A" * 100
        result = _generate_demo_result(long_line, "Test Job")
        assert result.candidate_name == "Demo Candidate"
