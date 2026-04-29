"""
Ingestion Service — Universal document ingestion pipeline.
Supports EPUB, PDF, DOCX, TXT, and Markdown files.
All documents are chunked with semantic boundaries and stored with rich metadata.
"""

import os
import logging
import re
from datetime import datetime
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.services.rag_service import store_documents_batch

logger = logging.getLogger(__name__)

# ─── Text Splitter Configuration ────────────────────────────────────────

_text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=150,
    separators=["\n\n", "\n", ". ", ", ", " ", ""],
    length_function=len,
    is_separator_regex=False,
)


# ─── Utility Functions ─────────────────────────────────────────────────


def _clean_source_name(name: str) -> str:
    """
    Clean a filename/source name to extract a clean title.
    Removes extensions, Z-Library tags, and trailing download counters.
    """
    # Remove extension if present
    stem = Path(name).stem

    # Remove patterns in parentheses that look like library tags (z-lib, 1lib, etc.)
    stem = re.sub(
        r"\(.*?(z-lib|1lib|z-library|libgen|zlibrary).*?\)",
        "",
        stem,
        flags=re.IGNORECASE,
    )

    # Remove trailing download counters like -1, (1), etc.
    stem = re.sub(r"-\d+$", "", stem)
    stem = re.sub(r"\(\d+\)$", "", stem)

    # Cleanup trailing underscores, dashes, and extra whitespace
    stem = stem.strip().rstrip("_").rstrip("-").strip()

    return stem if stem else name


# ─── Format-Specific Extractors ────────────────────────────────────────


def _extract_epub(file_path: str) -> list[tuple[str, dict]]:
    """Extract text and per-chapter metadata from an EPUB file."""
    import ebooklib
    from ebooklib import epub
    from bs4 import BeautifulSoup

    book = epub.read_epub(file_path)
    chapters = []

    for item in book.get_items():
        if item.get_type() == ebooklib.ITEM_DOCUMENT:
            raw = item.get_content()
            soup = BeautifulSoup(raw, "html.parser")
            for tag in soup(["script", "style"]):
                tag.extract()
            text = soup.get_text(separator=" ").strip()

            if len(text) < 100:
                continue

            chapters.append((
                text,
                {"chapter": item.get_name()},
            ))

    return chapters


def _extract_pdf(file_path: str) -> list[tuple[str, dict]]:
    """Extract text and per-page metadata from a PDF file."""
    from pypdf import PdfReader

    reader = PdfReader(file_path)
    pages = []

    for i, page in enumerate(reader.pages):
        try:
            text = page.extract_text()
            if text and text.strip() and len(text.strip()) >= 50:
                pages.append((
                    text.strip(),
                    {"chapter": f"page_{i + 1}"},
                ))
        except Exception as e:
            logger.warning(f"Could not extract text from page {i + 1}: {e}")

    return pages


def _extract_docx(file_path: str) -> list[tuple[str, dict]]:
    """Extract text from a DOCX file."""
    import docx2txt

    text = docx2txt.process(file_path)
    if not text or len(text.strip()) < 50:
        return []

    return [(text.strip(), {"chapter": "full_document"})]


def _extract_text(file_path: str) -> list[tuple[str, dict]]:
    """Extract text from a plain text or markdown file."""
    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()

    if not text or len(text.strip()) < 50:
        return []

    return [(text.strip(), {"chapter": "full_document"})]


# ─── Format Registry ───────────────────────────────────────────────────

_EXTRACTORS = {
    ".epub": _extract_epub,
    ".pdf": _extract_pdf,
    ".docx": _extract_docx,
    ".txt": _extract_text,
    ".md": _extract_text,
}

SUPPORTED_EXTENSIONS = list(_EXTRACTORS.keys())


# ─── Public API ─────────────────────────────────────────────────────────


def ingest_file(
    file_path: str,
    doc_type: str = "reference",
    extra_metadata: dict | None = None,
) -> dict:
    """
    Ingest a document file into the knowledge base.

    Automatically detects the format, extracts text, chunks it with
    semantic boundaries, and stores in ChromaDB with rich metadata.

    Args:
        file_path: Absolute or relative path to the document file.
        doc_type: Category label (e.g., "methodology_book", "interview_guide",
                  "company_policy", "reference").
        extra_metadata: Additional metadata to attach to every chunk.

    Returns:
        Dict with ingestion results: chunks_stored, source, status.
    """
    if not os.path.exists(file_path):
        return {"status": "error", "error": f"File not found: {file_path}"}

    ext = Path(file_path).suffix.lower()
    if ext not in _EXTRACTORS:
        return {
            "status": "error",
            "error": (
                f"Unsupported format: {ext}. "
                f"Supported: {', '.join(SUPPORTED_EXTENSIONS)}"
            ),
        }

    source_name = _clean_source_name(os.path.basename(file_path))
    logger.info(f"📖 Ingesting '{source_name}' ({ext} format)...")

    # Step 1: Extract raw text sections
    try:
        sections = _EXTRACTORS[ext](file_path)
    except Exception as e:
        logger.error(f"Extraction failed for '{source_name}': {e}")
        return {"status": "error", "error": f"Extraction failed: {e}"}

    if not sections:
        return {
            "status": "error",
            "error": "No extractable text found in the document.",
        }

    # Step 2: Chunk all sections with semantic boundaries
    all_chunks = []
    all_metadatas = []
    now = datetime.now().isoformat()

    for section_text, section_meta in sections:
        chunks = _text_splitter.split_text(section_text)

        for i, chunk in enumerate(chunks):
            meta = {
                "source": source_name,
                "type": doc_type,
                "chapter": section_meta.get("chapter", ""),
                "chunk_index": i,
                "total_chunks_in_section": len(chunks),
                "ingested_at": now,
                "format": ext.lstrip("."),
            }
            # Merge extra metadata
            if extra_metadata:
                meta.update(extra_metadata)

            all_chunks.append(chunk)
            all_metadatas.append(meta)

    # Step 3: Store in vector DB
    stored = store_documents_batch(all_chunks, all_metadatas)

    result = {
        "status": "success",
        "source": source_name,
        "format": ext.lstrip("."),
        "sections_found": len(sections),
        "chunks_stored": stored,
        "doc_type": doc_type,
    }

    logger.info(
        f"✅ Ingestion complete: {stored} chunks from '{source_name}'"
    )
    return result


def ingest_text(
    text: str,
    source_name: str = "manual_input",
    doc_type: str = "reference",
    extra_metadata: dict | None = None,
) -> dict:
    """
    Ingest raw text directly into the knowledge base.

    Args:
        text: The text content to ingest.
        source_name: Label for the source.
        doc_type: Category label for the document type.
        extra_metadata: Additional metadata to attach.

    Returns:
        Dict with ingestion results.
    """
    if not text or len(text.strip()) < 50:
        return {
            "status": "error",
            "error": "Text is too short (minimum 50 characters).",
        }

    chunks = _text_splitter.split_text(text.strip())
    now = datetime.now().isoformat()
    source_name = _clean_source_name(source_name)

    all_metadatas = []
    for i, _chunk in enumerate(chunks):
        meta = {
            "source": source_name,
            "type": doc_type,
            "chapter": "full_text",
            "chunk_index": i,
            "total_chunks_in_section": len(chunks),
            "ingested_at": now,
            "format": "text",
        }
        if extra_metadata:
            meta.update(extra_metadata)
        all_metadatas.append(meta)

    stored = store_documents_batch(chunks, all_metadatas)

    return {
        "status": "success",
        "source": source_name,
        "format": "text",
        "sections_found": 1,
        "chunks_stored": stored,
        "doc_type": doc_type,
    }
