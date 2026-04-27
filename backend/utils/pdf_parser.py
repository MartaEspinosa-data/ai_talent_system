"""
PDF text extraction utility.
Handles edge cases like empty pages and extraction errors.
"""

from pypdf import PdfReader
from typing import BinaryIO
import logging

logger = logging.getLogger(__name__)


def extract_text_from_pdf(file: BinaryIO) -> str:
    """
    Extract text content from a PDF file.

    Args:
        file: A file-like object containing PDF data.

    Returns:
        Extracted text as a single string, with pages separated by newlines.

    Raises:
        ValueError: If the PDF is empty or no text could be extracted.
    """
    try:
        reader = PdfReader(file)
    except Exception as e:
        logger.error(f"Failed to read PDF: {e}")
        raise ValueError(f"Could not read PDF file: {e}")

    if len(reader.pages) == 0:
        raise ValueError("PDF file has no pages")

    text_parts = []
    for i, page in enumerate(reader.pages):
        try:
            content = page.extract_text()
            if content and content.strip():
                text_parts.append(content.strip())
        except Exception as e:
            logger.warning(f"Could not extract text from page {i + 1}: {e}")
            continue

    if not text_parts:
        raise ValueError(
            "Could not extract any text from the PDF. "
            "The file might be scanned/image-based."
        )

    full_text = "\n\n".join(text_parts)
    logger.info(
        f"Extracted {len(full_text)} characters from {len(reader.pages)} pages"
    )
    return full_text
