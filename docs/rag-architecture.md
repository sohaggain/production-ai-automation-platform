# RAG Architecture

## Pipeline
```mermaid
flowchart LR
    Doc[Source Document] --> Chunk[chunk_text - sliding window]
    Chunk --> Embed[EmbeddingProvider]
    Embed --> Store[(pgvector: document_chunks)]
    Query[User Query] --> QEmbed[Embed query]
    QEmbed --> Search[Vector similarity search - top_k]
    Search --> Chunks[Retrieved chunks]
    Chunks --> Prompt[Grounded prompt with numbered context]
    Prompt --> LLM[Claude generation]
    LLM --> Answer[Answer + cited sources]
```

## Ingestion (`src/rag/ingestion.py`)
- **Chunking**: sliding-window, 800 chars with 100-char overlap by default (configurable in `config/settings.yaml`). This is a simple, dependency-free baseline; swap for `RecursiveCharacterTextSplitter` (LangChain) for markdown/code-aware splitting.
- **Idempotency**: `content_hash()` (SHA-256 of the source text) is used as/derives the document id, so re-ingesting identical content is detectable rather than silently duplicating chunks.
- **Embeddings**: OpenAI `text-embedding-3-small` by default.

## Vector database
- **Default**: PostgreSQL + `pgvector` (`PgVectorStore` in `src/rag/vector_store.py`) — keeps infrastructure minimal (one database, not two) for the expected corpus size.
- **Swappable**: `VECTOR_STORE_PROVIDER` env var selects the backend; Pinecone/Qdrant credentials are already in `.env.example` for when corpus size or query volume justifies a dedicated vector DB.

## Retrieval
- Top-k cosine similarity search (`<=>` operator in pgvector) — `top_k` defaults to 5, configurable per-query via the `/rag/query` API.
- **Reranking**: not yet implemented; recommended next step if retrieval precision becomes a problem (e.g. a cross-encoder rerank of the top 20 before truncating to top 5).

## Generation & citations
- `generate_answer()` builds a prompt where each retrieved chunk is numbered (`[1]`, `[2]`, ...) and instructs the model to cite by number and to say so explicitly if the answer isn't in context — this is the primary hallucination mitigation for this pipeline.
- The API response includes `sources` (document id + similarity score) alongside the answer so a UI can render citations.

## Database schema
See `docs/database-schema.md` for the `document_chunks` table DDL (id, document_id, content, embedding vector(1536), metadata, created_at).
