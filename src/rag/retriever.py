"""
Retrieval + (optional) reranking + answer generation with citations.
"""
from src.core.config import get_settings
from src.rag.embeddings import EmbeddingProvider, OpenAIEmbeddingProvider
from src.rag.vector_store import RetrievedChunk, VectorStore, get_vector_store


def retrieve(
    query: str,
    top_k: int = 5,
    embedding_provider: EmbeddingProvider | None = None,
    vector_store: VectorStore | None = None,
) -> list[RetrievedChunk]:
    embedding_provider = embedding_provider or OpenAIEmbeddingProvider()
    vector_store = vector_store or get_vector_store()

    query_embedding = embedding_provider.embed([query])[0]
    return vector_store.query(query_embedding, top_k=top_k)


def generate_answer(query: str, chunks: list[RetrievedChunk]) -> dict:
    """Builds a grounded prompt from retrieved chunks and calls the LLM.
    Returns the answer plus the source chunks used, for citation display."""
    settings = get_settings()
    if not settings.anthropic_api_key:
        raise RuntimeError("ANTHROPIC_API_KEY is not configured — set it in .env to enable generation.")

    context_block = "\n\n".join(f"[{i+1}] {c.content}" for i, c in enumerate(chunks))
    prompt = (
        "Answer the question using ONLY the numbered context below. "
        "Cite sources like [1], [2]. If the answer is not in the context, say so.\n\n"
        f"Context:\n{context_block}\n\nQuestion: {query}"
    )

    from anthropic import Anthropic

    client = Anthropic(api_key=settings.anthropic_api_key)
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}],
    )
    answer_text = "".join(block.text for block in response.content if block.type == "text")
    return {
        "answer": answer_text,
        "sources": [{"document_id": c.document_id, "score": c.score} for c in chunks],
    }
