"""
Document ingestion pipeline: chunk -> embed -> upsert.
"""
import hashlib

from src.rag.embeddings import EmbeddingProvider, OpenAIEmbeddingProvider
from src.rag.vector_store import VectorStore, get_vector_store


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 100) -> list[str]:
    """Simple sliding-window chunker. Swap for a semantic/markdown-aware
    splitter (e.g. LangChain's RecursiveCharacterTextSplitter) for production use."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return [c for c in chunks if c.strip()]


def ingest_document(
    document_id: str,
    text: str,
    metadata: dict,
    embedding_provider: EmbeddingProvider | None = None,
    vector_store: VectorStore | None = None,
) -> int:
    embedding_provider = embedding_provider or OpenAIEmbeddingProvider()
    vector_store = vector_store or get_vector_store()

    chunks = chunk_text(text)
    embeddings = embedding_provider.embed(chunks)
    vector_store.upsert(document_id, chunks, embeddings, metadata)
    return len(chunks)


def content_hash(text: str) -> str:
    """Used to detect duplicate ingestion (idempotency)."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
