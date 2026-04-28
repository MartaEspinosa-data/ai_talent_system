"""
Ingest a book (EPUB, PDF, DOCX, TXT) into the RAG knowledge base.
Uses the universal IngestService for smart chunking and rich metadata.

Usage:
    python scripts/ingest_book.py <file_path> [--type methodology_book]
"""

import sys
import argparse
import logging
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from backend.services.ingest_service import ingest_file, SUPPORTED_EXTENSIONS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(
        description="Ingest a document into the AI Talent knowledge base."
    )
    parser.add_argument(
        "file_path",
        nargs="?",
        default="backend/books/Who The A Method for Hiring_ (z-library.sk, 1lib.sk, z-lib.sk)-1.epub",
        help="Path to the document to ingest.",
    )
    parser.add_argument(
        "--type",
        default="methodology_book",
        help="Document type label (e.g., methodology_book, interview_guide, company_policy).",
    )
    args = parser.parse_args()

    ext = Path(args.file_path).suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        logger.error(
            f"Unsupported format: {ext}. "
            f"Supported: {', '.join(SUPPORTED_EXTENSIONS)}"
        )
        sys.exit(1)

    result = ingest_file(
        file_path=args.file_path,
        doc_type=args.type,
    )

    if result["status"] == "success":
        logger.info(f"✅ Done! {result['chunks_stored']} chunks stored from '{result['source']}'")
    else:
        logger.error(f"❌ Ingestion failed: {result.get('error', 'Unknown error')}")
        sys.exit(1)


if __name__ == "__main__":
    main()
