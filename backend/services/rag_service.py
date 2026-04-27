"""
RAG Service — ChromaDB vector retrieval layer.
Stores document embeddings and retrieves relevant context.
"""

import logging
from backend.config import settings

logger = logging.getLogger(__name__)

# Lazy initialization to avoid import errors when deps are missing
_vector_store = None


def _get_vector_store():
    """Lazy-initialize the ChromaDB vector store."""
    global _vector_store

    if _vector_store is not None:
        return _vector_store

    if not settings.has_openai_key:
        logger.warning("OpenAI API key not configured — RAG service disabled")
        return None

    try:
        from langchain_chroma import Chroma
        from langchain_openai import OpenAIEmbeddings

        embeddings = OpenAIEmbeddings(
            model="text-embedding-3-small",
            openai_api_key=settings.OPENAI_API_KEY,
            openai_api_base=settings.OPENAI_BASE_URL,
        )

        _vector_store = Chroma(
            collection_name="talent_docs",
            embedding_function=embeddings,
            persist_directory=settings.CHROMA_PERSIST_DIR,
        )

        logger.info(
            f"ChromaDB initialized at '{settings.CHROMA_PERSIST_DIR}'"
        )
        return _vector_store

    except Exception as e:
        logger.error(f"Failed to initialize ChromaDB: {e}")
        return None


def store_document(text: str, metadata: dict | None = None) -> bool:
    """
    Store a document in the vector store for future retrieval.

    Args:
        text: Document text content.
        metadata: Optional metadata dict (e.g., candidate name, date).

    Returns:
        True if stored successfully, False otherwise.
    """
    store = _get_vector_store()
    if store is None:
        return False

    try:
        from langchain_core.documents import Document

        doc = Document(
            page_content=text,
            metadata=metadata or {},
        )
        store.add_documents([doc])
        logger.info(f"Stored document ({len(text)} chars) in vector store")
        return True

    except Exception as e:
        logger.error(f"Failed to store document: {e}")
        return False


def retrieve_context(query: str, k: int = 3) -> str:
    """
    Retrieve relevant context from the vector store.

    Args:
        query: The search query (typically the job description).
        k: Number of similar documents to retrieve.

    Returns:
        Concatenated text of the most relevant documents,
        or empty string if retrieval fails.
    """
    store = _get_vector_store()
    if store is None:
        return ""

    try:
        # Check if the collection has any documents
        collection = store._collection
        if collection.count() == 0:
            logger.info("Vector store is empty — no context to retrieve")
            return ""

        docs = store.similarity_search(query, k=k)
        context = "\n\n---\n\n".join([doc.page_content for doc in docs])
        logger.info(
            f"Retrieved {len(docs)} documents ({len(context)} chars) "
            f"from vector store"
        )
        return context

    except Exception as e:
        logger.error(f"Failed to retrieve context: {e}")
        return ""
