from functools import lru_cache
from typing import Any

import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

from app.core.config import get_settings
from app.core.logging_config import get_logger

settings = get_settings()
logger = get_logger("app.ai.rag_service")


@lru_cache
def _get_embedding_function() -> SentenceTransformerEmbeddingFunction:
    # all-MiniLM-L6-v2: small, fast, good enough for SOP/policy retrieval —
    # matches the "Sentence Transformers" embeddings choice in the tech stack.
    return SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")


@lru_cache
def get_chroma_client() -> chromadb.HttpClient:
    return chromadb.HttpClient(host=settings.chroma_host, port=settings.chroma_port)


def _get_collection():
    client = get_chroma_client()
    return client.get_or_create_collection(
        name=settings.chroma_collection,
        embedding_function=_get_embedding_function(),
    )


def ingest_document(doc_id: str, text: str, metadata: dict[str, Any]) -> int:
    """
    Chunks and embeds a document into the knowledge base. Not exposed via any
    API endpoint in Milestone 3 (no RAG upload UI per scope) — this exists so
    the Knowledge Agent has something real to retrieve when tested, and so
    Milestone 4/5 can wire a real upload flow straight into this function.
    Returns the number of chunks ingested.
    """
    chunk_size = 800
    chunks = [text[i : i + chunk_size] for i in range(0, len(text), chunk_size)] or [text]
    collection = _get_collection()
    collection.add(
        ids=[f"{doc_id}-chunk-{i}" for i in range(len(chunks))],
        documents=chunks,
        metadatas=[{**metadata, "chunk_index": i} for i in range(len(chunks))],
    )
    return len(chunks)


def query(query_text: str, n_results: int = 3) -> list[dict[str, Any]]:
    """
    Retrieves the most relevant chunks for a query. Returns an empty list —
    never raises — if the collection is empty or ChromaDB is unreachable, so
    the Knowledge Agent can always run, even with zero documents ingested.
    """
    try:
        collection = _get_collection()
        if collection.count() == 0:
            return []
        results = collection.query(query_texts=[query_text], n_results=min(n_results, collection.count()))
        hits = []
        docs = results.get("documents", [[]])[0]
        metas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]
        for doc, meta, dist in zip(docs, metas, distances):
            hits.append({"text": doc, "metadata": meta, "distance": dist})
        return hits
    except Exception as exc:  # noqa: BLE001 - RAG must never break the pipeline
        logger.warning("chromadb_query_failed", extra={"context": {"error": str(exc)}})
        return []
