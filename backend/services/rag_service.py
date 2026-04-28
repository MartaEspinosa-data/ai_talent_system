"""
RAG Service — ChromaDB vector retrieval layer.
Stores document embeddings and retrieves relevant context.
Supports filtered retrieval, MMR diversity search, and relevance scoring.
"""

import logging
from datetime import datetime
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


# ─── Document Storage ───────────────────────────────────────────────────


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

        # Enrich metadata with timestamp if not present
        meta = metadata or {}
        if "ingested_at" not in meta:
            meta["ingested_at"] = datetime.now().isoformat()

        doc = Document(
            page_content=text,
            metadata=meta,
        )
        store.add_documents([doc])
        logger.info(f"Stored document ({len(text)} chars) in vector store")
        return True

    except Exception as e:
        logger.error(f"Failed to store document: {e}")
        return False


def store_documents_batch(texts: list[str], metadatas: list[dict]) -> int:
    """
    Store multiple documents in a single batch for efficiency.

    Args:
        texts: List of document text contents.
        metadatas: List of metadata dicts (one per text).

    Returns:
        Number of documents successfully stored.
    """
    store = _get_vector_store()
    if store is None:
        return 0

    try:
        from langchain_core.documents import Document

        now = datetime.now().isoformat()
        docs = []
        for text, meta in zip(texts, metadatas):
            if "ingested_at" not in meta:
                meta["ingested_at"] = now
            docs.append(Document(page_content=text, metadata=meta))

        store.add_documents(docs)
        logger.info(f"Batch-stored {len(docs)} documents in vector store")
        return len(docs)

    except Exception as e:
        logger.error(f"Failed to batch-store documents: {e}")
        return 0


# ─── Context Retrieval ──────────────────────────────────────────────────


def retrieve_context(
    query: str,
    k: int = 5,
    search_type: str = "mmr",
    filter_metadata: dict | None = None,
    score_threshold: float = 0.3,
) -> tuple[str, list[dict]]:
    """
    Retrieve relevant context from the vector store.

    Args:
        query: The search query (typically the job description).
        k: Number of similar documents to retrieve.
        search_type: "similarity" for plain cosine, "mmr" for diverse results.
        filter_metadata: Optional ChromaDB where-clause dict for filtering.
        score_threshold: Minimum relevance score (0-1) to include a result.

    Returns:
        Tuple of (concatenated context text, list of source metadata dicts).
    """
    store = _get_vector_store()
    if store is None:
        return "", []

    try:
        # Check if the collection has any documents
        collection = store._collection
        if collection.count() == 0:
            logger.info("Vector store is empty — no context to retrieve")
            return "", []

        search_kwargs = {"k": k}
        if filter_metadata:
            search_kwargs["filter"] = filter_metadata

        if search_type == "mmr":
            # MMR: fetch more candidates, then select diverse subset
            search_kwargs["fetch_k"] = max(k * 3, 15)
            search_kwargs["lambda_mult"] = 0.7
            docs = store.max_marginal_relevance_search(
                query, **search_kwargs
            )
            # MMR doesn't return scores directly, so we include all
            sources = []
            for doc in docs:
                source_info = {
                    "source": doc.metadata.get("source", "Unknown"),
                    "type": doc.metadata.get("type", "Unknown"),
                    "chapter": doc.metadata.get("chapter", ""),
                    "chunk_index": doc.metadata.get("chunk_index", ""),
                }
                sources.append(source_info)

            context = "\n\n---\n\n".join([doc.page_content for doc in docs])

        else:
            # Similarity search with relevance scores
            docs_with_scores = store.similarity_search_with_relevance_scores(
                query, **search_kwargs
            )

            # Filter by score threshold
            filtered = [
                (doc, score)
                for doc, score in docs_with_scores
                if score >= score_threshold
            ]

            if not filtered:
                logger.info(
                    f"No documents above relevance threshold {score_threshold}"
                )
                return "", []

            sources = []
            for doc, score in filtered:
                source_info = {
                    "source": doc.metadata.get("source", "Unknown"),
                    "type": doc.metadata.get("type", "Unknown"),
                    "chapter": doc.metadata.get("chapter", ""),
                    "chunk_index": doc.metadata.get("chunk_index", ""),
                    "relevance_score": round(score, 3),
                }
                sources.append(source_info)

            context = "\n\n---\n\n".join(
                [doc.page_content for doc, _ in filtered]
            )

        logger.info(
            f"Retrieved {len(sources)} documents ({len(context)} chars) "
            f"via {search_type} search"
        )
        return context, sources

    except Exception as e:
        logger.error(f"Failed to retrieve context: {e}")
        return "", []


# ─── Knowledge Base Management ──────────────────────────────────────────


def get_collection_stats() -> dict:
    """
    Get statistics about the knowledge base.

    Returns:
        Dict with count, sources breakdown, and types breakdown.
    """
    store = _get_vector_store()
    if store is None:
        return {"count": 0, "sources": {}, "types": {}, "status": "disabled"}

    try:
        collection = store._collection
        count = collection.count()

        if count == 0:
            return {
                "count": 0,
                "sources": {},
                "types": {},
                "status": "empty",
            }

        # Get all metadata to compute breakdowns
        all_data = collection.get(include=["metadatas"])
        metadatas = all_data.get("metadatas", [])

        sources = {}
        types = {}
        for meta in metadatas:
            src = meta.get("source", "Unknown")
            sources[src] = sources.get(src, 0) + 1

            doc_type = meta.get("type", "Unknown")
            types[doc_type] = types.get(doc_type, 0) + 1

        return {
            "count": count,
            "sources": sources,
            "types": types,
            "status": "active",
        }

    except Exception as e:
        logger.error(f"Failed to get collection stats: {e}")
        return {"count": 0, "sources": {}, "types": {}, "error": str(e)}


def delete_documents_by_source(source_name: str) -> int:
    """
    Delete all documents from a specific source.

    Args:
        source_name: The source metadata value to match.

    Returns:
        Number of documents deleted.
    """
    store = _get_vector_store()
    if store is None:
        return 0

    try:
        collection = store._collection

        # Find document IDs matching the source
        results = collection.get(
            where={"source": source_name},
            include=[],
        )
        doc_ids = results.get("ids", [])

        if not doc_ids:
            logger.info(f"No documents found for source '{source_name}'")
            return 0

        collection.delete(ids=doc_ids)
        logger.info(
            f"Deleted {len(doc_ids)} documents from source '{source_name}'"
        )
        return len(doc_ids)

    except Exception as e:
        logger.error(f"Failed to delete documents: {e}")
        return 0


def search_knowledge_base(
    query: str, k: int = 5
) -> list[dict]:
    """
    Search the knowledge base and return results with metadata (debug/preview tool).

    Args:
        query: Search query text.
        k: Number of results to return.

    Returns:
        List of dicts with content preview, metadata, and score.
    """
    store = _get_vector_store()
    if store is None:
        return []

    try:
        collection = store._collection
        if collection.count() == 0:
            return []

        docs_with_scores = store.similarity_search_with_relevance_scores(
            query, k=k
        )

        results = []
        for doc, score in docs_with_scores:
            results.append({
                "content_preview": doc.page_content[:200] + "..."
                if len(doc.page_content) > 200
                else doc.page_content,
                "metadata": doc.metadata,
                "relevance_score": round(score, 3),
            })

        return results

    except Exception as e:
        logger.error(f"Knowledge base search failed: {e}")
        return []
