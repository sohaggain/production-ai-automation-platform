"""
Vector store abstraction over pgvector (default), with Pinecone/Qdrant as
alternative backends selected via VECTOR_STORE_PROVIDER.
"""
from dataclasses import dataclass

from src.core.config import get_settings


@dataclass
class RetrievedChunk:
    document_id: str
    content: str
    score: float
    metadata: dict


class VectorStore:
    def upsert(self, document_id: str, chunks: list[str], embeddings: list[list[float]], metadata: dict) -> None:
        raise NotImplementedError

    def query(self, embedding: list[float], top_k: int = 5) -> list[RetrievedChunk]:
        raise NotImplementedError


class PgVectorStore(VectorStore):
    """
    Uses PostgreSQL + the pgvector extension. Requires:
        CREATE EXTENSION IF NOT EXISTS vector;
    and a `document_chunks` table with an `embedding vector(1536)` column
    (see docs/database-schema.md for the full DDL).
    """
    def __init__(self):
        self.settings = get_settings()

    def upsert(self, document_id: str, chunks: list[str], embeddings: list[list[float]], metadata: dict) -> None:
        # Implementation notes (see docs/rag-architecture.md for full detail):
        # INSERT INTO document_chunks (document_id, content, embedding, metadata)
        # VALUES (%s, %s, %s, %s) for each chunk/embedding pair, batched in a transaction.
        raise NotImplementedError("Wire this to a live Postgres connection with pgvector installed.")

    def query(self, embedding: list[float], top_k: int = 5) -> list[RetrievedChunk]:
        # SELECT document_id, content, metadata, 1 - (embedding <=> %s) AS score
        # FROM document_chunks ORDER BY embedding <=> %s LIMIT %s;
        raise NotImplementedError("Wire this to a live Postgres connection with pgvector installed.")


def get_vector_store() -> VectorStore:
    settings = get_settings()
    if settings.vector_store_provider == "pgvector":
        return PgVectorStore()
    raise ValueError(f"Unsupported vector store provider: {settings.vector_store_provider}")
