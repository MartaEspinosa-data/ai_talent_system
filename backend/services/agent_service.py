"""
Agent Service — LLM orchestration layer.
Coordinates OpenAI analysis, RAG retrieval, and memory persistence.
This is the core intelligence of the system.
"""

import json
import logging
from openai import OpenAI

from backend.config import settings
from backend.schemas import AnalysisResult
from backend.services.rag_service import retrieve_context, store_document
from backend.services.memory_service import save_analysis

logger = logging.getLogger(__name__)

# ─── System Prompt ──────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are an expert AI Recruitment Analyst. Your task is to analyze 
a candidate's CV against a job description and provide a structured evaluation.

You MUST respond with valid JSON only, no markdown, no explanation outside the JSON.

The JSON must have this exact structure:
{
    "candidate_name": "Name extracted from the CV or 'Unknown Candidate'",
    "job_title": "Job title extracted from the job description",
    "score": <integer 1-10>,
    "summary": "Executive summary in 2-3 sentences",
    "strengths": ["strength 1", "strength 2", "strength 3", "strength 4", "strength 5"],
    "weaknesses": ["gap 1", "gap 2", "gap 3"],
    "interview_questions": [
        "Question 1 tailored to this specific candidate and role",
        "Question 2",
        "Question 3",
        "Question 4",
        "Question 5"
    ],
    "recommendation": "STRONG YES | YES | MAYBE | NO",
    "confidence_score": <integer 0-100>,
    "risk_level": "Low | Medium | High",
    "strengths": ["list", "of", "strings"],
    "weaknesses": ["list", "of", "strings"],
    "interview_questions": ["list", "of", "strings"]
}

Scoring guide:
- 9-10: Exceptional match, exceeds requirements
- 7-8: Strong match, meets most requirements  
- 5-6: Moderate match, some gaps but potential
- 3-4: Weak match, significant gaps
- 1-2: Poor match, does not meet requirements

Be thorough, specific, and honest in your analysis."""


# ─── Demo/Mock Response ────────────────────────────────────────────────

def _generate_demo_result(cv_text: str, job_description: str) -> AnalysisResult:
    """Generate a realistic demo result when no OpenAI key is available."""
    # Extract a rough "name" from the first line of the CV
    first_line = cv_text.strip().split("\n")[0].strip()
    candidate_name = first_line if len(first_line) < 60 else "Demo Candidate"

    # Extract job title from job description
    jd_first_line = job_description.strip().split("\n")[0].strip()
    job_title = jd_first_line if len(jd_first_line) < 80 else "Software Engineer"

    return AnalysisResult(
        candidate_name=candidate_name,
        job_title=job_title,
        score=7,
        summary=(
            f"This is a DEMO analysis (no OpenAI API key configured). "
            f"In production, GPT-4o-mini would provide a real analysis of the candidate's "
            f"CV against the '{job_title}' role. Configure your OPENAI_API_KEY in .env "
            f"to enable AI-powered analysis."
        ),
        strengths=[
            "CV successfully parsed and processed",
            "System architecture is working end-to-end",
            "RAG retrieval pipeline is operational",
            "Memory persistence layer is functional",
            "API response schema is validated",
        ],
        weaknesses=[
            "OpenAI API key not configured — using demo mode",
            "Real AI analysis requires a valid API key",
            "Vector embeddings not generated in demo mode",
        ],
        interview_questions=[
            "Tell me about your most challenging project and how you overcame obstacles.",
            "How do you approach learning new technologies?",
            "Describe a situation where you had to work under tight deadlines.",
            "What's your experience with the technologies listed in this role?",
            "Where do you see yourself in 3-5 years?",
        ],
        recommendation="MAYBE",
        confidence_score=92,
        risk_level="Low",
    )


# ─── Core Analysis ──────────────────────────────────────────────────────

def process_candidate(cv_text: str, job_description: str) -> tuple[AnalysisResult, str, list[str]]:
    """
    Analyze a candidate's CV against a job description.

    This is the main orchestration function that:
    1. Retrieves relevant context from the vector store (RAG)
    2. Sends the prompt to OpenAI for analysis
    3. Stores the CV in the vector store for future reference
    4. Persists the result in SQLite

    Args:
        cv_text: Extracted text from the candidate's CV.
        job_description: The job description to match against.

    Returns:
        Tuple of (AnalysisResult, mode, rag_sources) where mode is 'ai' or 'demo'
        and rag_sources is a list of source labels used in the analysis.
    """
    rag_sources = []

    # ── Step 1: Check if we can use real AI ──
    if not settings.has_openai_key:
        logger.info("No OpenAI key — generating demo result")
        result = _generate_demo_result(cv_text, job_description)
        mode = "demo"
    else:
        # ── Step 2: Retrieve RAG context ──
        rag_context, sources = retrieve_context(job_description)
        context_note = ""
        if rag_context:
            # Build source attribution labels
            seen = set()
            for src in sources:
                label = src.get("source", "Unknown")
                chapter = src.get("chapter", "")
                if chapter and chapter != "full_document":
                    label = f"{label} — {chapter}"
                if label not in seen:
                    seen.add(label)
                    rag_sources.append(label)
            context_note = (
                f"\n\n--- ADDITIONAL CONTEXT FROM PREVIOUS ANALYSES ---\n"
                f"{rag_context}\n"
                f"--- END CONTEXT ---"
            )

        # ── Step 3: Build the prompt ──
        user_prompt = (
            f"## CANDIDATE CV\n\n{cv_text}\n\n"
            f"## JOB DESCRIPTION\n\n{job_description}"
            f"{context_note}"
        )

        # ── Step 4: Call OpenAI / OpenRouter ──
        try:
            client = OpenAI(
                api_key=settings.OPENAI_API_KEY,
                base_url=settings.OPENAI_BASE_URL
            )
            response = client.chat.completions.create(
                model=settings.OPENAI_MODEL_NAME,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT + "\nIMPORTANT: YOUR ENTIRE RESPONSE MUST BE A SINGLE VALID JSON OBJECT. DO NOT INCLUDE ANY TEXT BEFORE OR AFTER THE JSON."},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.1,
                max_tokens=2000,
            )

            raw_json = response.choices[0].message.content
            parsed = json.loads(raw_json)
            result = AnalysisResult(**parsed)
            mode = "ai"

            logger.info(
                f"AI analysis complete: score={result.score}, "
                f"rec={result.recommendation}"
            )

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse OpenAI response as JSON: {e}")
            result = _generate_demo_result(cv_text, job_description)
            result.summary = (
                f"AI analysis failed (invalid JSON response). "
                f"Showing demo result instead. Error: {e}"
            )
            mode = "demo"

        except Exception as e:
            logger.error(f"OpenAI API call failed: {e}")
            result = _generate_demo_result(cv_text, job_description)
            result.summary = (
                f"AI analysis failed: {e}. Showing demo result instead."
            )
            mode = "demo"

    # ── Step 5: Store CV in vector store for future RAG ──
    store_document(
        text=cv_text[:2000],  # Store first 2000 chars to avoid token limits
        metadata={
            "type": "cv",
            "candidate": result.candidate_name,
            "score": result.score,
        },
    )

    # ── Step 6: Persist to SQLite ──
    save_analysis(
        candidate_name=result.candidate_name,
        job_title=result.job_title,
        score=result.score,
        recommendation=result.recommendation,
        result_dict=result.model_dump(),
        mode=mode,
    )

    return result, mode, rag_sources
