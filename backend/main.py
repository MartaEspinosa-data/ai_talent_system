"""
AI Talent Intelligence System — FastAPI Backend.
Exposes REST endpoints for candidate analysis, history, and knowledge base management.
"""

import logging
import os
import tempfile
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from backend.config import settings
from backend.schemas import (
    AnalysisResponse,
    AnalysisDetailResponse,
    HistoryResponse,
    HistoryItem,
    KnowledgeBaseStats,
    KnowledgeUploadResponse,
    KnowledgeSearchResponse,
    KnowledgeSearchResult,
    KnowledgeDeleteResponse,
)
from backend.services.agent_service import process_candidate
from backend.utils.pdf_parser import extract_text_from_pdf
from backend.services.memory_service import get_history, get_total_count, get_analysis_by_id
from backend.services.rag_service import (
    get_collection_stats,
    search_knowledge_base,
    delete_documents_by_source,
)
from backend.services.ingest_service import ingest_file, SUPPORTED_EXTENSIONS

# ─── Logging Setup ──────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(name)-25s │ %(levelname)-7s │ %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

# ─── FastAPI App ─────────────────────────────────────────────────────────

app = FastAPI(
    title="AI Talent Intelligence API",
    description=(
        "Enterprise-grade recruitment analysis API. "
        "Analyzes candidate CVs against job descriptions using LLM agents, "
        "RAG retrieval, and persistent memory."
    ),
    version="1.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS — allow Streamlit frontend (local dev + Docker)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501",
        "http://ai_frontend:8501",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Core Endpoints ────────────────────────────────────────────────────

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "ai_mode": "enabled" if settings.has_openai_key else "demo",
        "version": "1.1.0",
    }


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_candidate(
    cv_file: UploadFile = File(
        ..., description="Candidate CV in PDF format"
    ),
    job_description: str = Form(
        ..., description="Job description text"
    ),
):
    """
    Analyze a candidate's CV against a job description.

    Accepts a PDF file and job description text, returns a structured
    analysis including compatibility score, strengths, weaknesses,
    and tailored interview questions.
    """
    # Validate file type
    if not cv_file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=415,
            detail="Only PDF files are supported. Please upload a .pdf file.",
        )

    # Extract text from PDF
    try:
        cv_text = extract_text_from_pdf(cv_file.file)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error processing PDF: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to process the PDF file. Please try again.",
        )

    # Validate job description
    if len(job_description.strip()) < 20:
        raise HTTPException(
            status_code=422,
            detail="Job description is too short. Please provide more detail.",
        )

    # Run analysis
    try:
        result, mode, rag_sources = process_candidate(cv_text, job_description)
        return AnalysisResponse(
            success=True, result=result, mode=mode, rag_sources=rag_sources
        )
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        return AnalysisResponse(success=False, error=str(e), mode="error")


@app.get("/history", response_model=HistoryResponse)
async def get_analysis_history(limit: int = 20):
    """
    Retrieve past analysis results.

    Returns the most recent analyses stored in the database.
    """
    try:
        items = get_history(limit=limit)
        total = get_total_count()

        history_items = [
            HistoryItem(
                id=item["id"],
                candidate_name=item["candidate_name"],
                job_title=item["job_title"],
                score=item["score"],
                recommendation=item["recommendation"],
                created_at=item["created_at"],
            )
            for item in items
        ]

        return HistoryResponse(success=True, items=history_items, total=total)
    except Exception as e:
        logger.error(f"Failed to retrieve history: {e}")
        return HistoryResponse(success=False)


@app.get("/analyze/{analysis_id}", response_model=AnalysisDetailResponse)
async def get_analysis_detail(analysis_id: int):
    """
    Retrieve a specific past analysis by ID.

    Returns the complete analysis including full result details.
    """
    record = get_analysis_by_id(analysis_id)
    if record is None:
        raise HTTPException(
            status_code=404,
            detail=f"Analysis #{analysis_id} not found.",
        )

    from backend.schemas import AnalysisResult

    return AnalysisDetailResponse(
        success=True,
        id=record["id"],
        candidate_name=record["candidate_name"],
        job_title=record["job_title"],
        score=record["score"],
        recommendation=record["recommendation"],
        result=AnalysisResult(**record["result"]),
        created_at=record["created_at"],
    )


# ─── Knowledge Base Endpoints ──────────────────────────────────────────

@app.get("/knowledge/stats", response_model=KnowledgeBaseStats)
async def knowledge_stats():
    """
    Get statistics about the RAG knowledge base.

    Returns document count, source breakdown, and type breakdown.
    """
    stats = get_collection_stats()
    return KnowledgeBaseStats(**stats)


@app.post("/knowledge/upload", response_model=KnowledgeUploadResponse)
async def knowledge_upload(
    file: UploadFile = File(
        ..., description="Document to ingest (PDF, EPUB, DOCX, TXT, MD)"
    ),
    doc_type: str = Form(
        default="reference",
        description="Document type label (e.g., methodology_book, interview_guide, reference)",
    ),
):
    """
    Upload and ingest a document into the RAG knowledge base.

    The document is chunked with semantic boundaries and stored with
    rich metadata for filtered retrieval during candidate analysis.
    """
    # Validate extension
    filename = file.filename or "unknown"
    ext = os.path.splitext(filename)[1].lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail=(
                f"Unsupported format: {ext}. "
                f"Supported: {', '.join(SUPPORTED_EXTENSIONS)}"
            ),
        )

    # Save to a temp file for processing
    try:
        suffix = ext
        with tempfile.NamedTemporaryFile(
            delete=False, suffix=suffix, dir=settings.CHROMA_PERSIST_DIR
        ) as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name

        # Ingest
        result = ingest_file(
            file_path=tmp_path,
            doc_type=doc_type,
            extra_metadata={"original_filename": filename},
        )

        # Clean up temp file
        try:
            os.unlink(tmp_path)
        except OSError:
            pass

        if result["status"] == "success":
            # Override source to use original filename
            result["source"] = filename
            return KnowledgeUploadResponse(success=True, **{
                k: v for k, v in result.items() if k != "status"
            })
        else:
            return KnowledgeUploadResponse(
                success=False, error=result.get("error", "Unknown error")
            )

    except Exception as e:
        logger.error(f"Knowledge upload failed: {e}")
        return KnowledgeUploadResponse(
            success=False, error=f"Upload failed: {e}"
        )


@app.get("/knowledge/search", response_model=KnowledgeSearchResponse)
async def knowledge_search(
    q: str = Query(..., description="Search query"),
    k: int = Query(default=5, ge=1, le=20, description="Number of results"),
):
    """
    Search the knowledge base — useful for testing retrieval quality.

    Returns matching documents with content previews and relevance scores.
    """
    results = search_knowledge_base(query=q, k=k)
    return KnowledgeSearchResponse(
        success=True,
        results=[KnowledgeSearchResult(**r) for r in results],
        query=q,
    )


@app.delete("/knowledge/documents", response_model=KnowledgeDeleteResponse)
async def knowledge_delete(
    source: str = Query(
        ..., description="Source name to delete all documents for"
    ),
):
    """
    Delete all documents from a specific source in the knowledge base.
    """
    deleted = delete_documents_by_source(source)
    return KnowledgeDeleteResponse(
        success=deleted > 0,
        deleted_count=deleted,
        source=source,
    )


# ─── Startup Event ──────────────────────────────────────────────────────

@app.on_event("startup")
async def startup_event():
    """Log startup information."""
    logger.info("=" * 60)
    logger.info("  AI Talent Intelligence System v1.1.0")
    logger.info(f"  AI Mode: {'ENABLED' if settings.has_openai_key else 'DEMO'}")
    logger.info(f"  Docs: http://localhost:{settings.API_PORT}/docs")
    logger.info("=" * 60)
