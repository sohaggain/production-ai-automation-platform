# Database Schema

## ER overview
```mermaid
erDiagram
    USERS ||--o{ AGENT_RUNS : triggers
    AGENT_RUNS ||--o{ APPROVAL_REQUESTS : "may create"
    AGENT_RUNS ||--o{ COST_LOGS : accrues
    DOCUMENTS ||--o{ DOCUMENT_CHUNKS : "split into"

    USERS {
        string id PK
        string email
        string hashed_password
        string role
        bool is_active
        datetime created_at
    }
    AGENT_RUNS {
        string id PK
        string workflow_name
        string triggered_by FK
        string status
        text input_payload
        text output_payload
        text error_message
        int token_usage
        float cost_usd
        datetime created_at
        datetime completed_at
    }
    APPROVAL_REQUESTS {
        string id PK
        string agent_run_id FK
        text action_description
        string status
        string reviewed_by FK
        datetime created_at
        datetime reviewed_at
    }
    COST_LOGS {
        string id PK
        string agent_run_id FK
        string provider
        string operation
        float cost_usd
        datetime created_at
    }
    DOCUMENTS {
        string id PK
        string source
        string title
        string content_hash
        int chunk_count
        text metadata_json
        datetime created_at
    }
    DOCUMENT_CHUNKS {
        string id PK
        string document_id FK
        text content
        vector embedding
        text metadata
    }
```

## Tables (see `src/models/` for the SQLAlchemy source of truth)
- **`users`** — auth + RBAC role.
- **`agent_runs`** — one row per workflow execution; the primary audit/observability record.
- **`approval_requests`** — human-in-the-loop gate records, linked to an `agent_runs.id`.
- **`cost_logs`** — granular per-call cost entries (finer-grained than `agent_runs.cost_usd`, which is the rollup).
- **`documents`** — RAG source metadata (not chunk content).
- **`document_chunks`** (pgvector, not yet a SQLAlchemy model — created directly via SQL, see below) — chunk text + embedding vector.

## `document_chunks` DDL (pgvector)
```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE document_chunks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id VARCHAR(36) NOT NULL REFERENCES documents(id),
    content TEXT NOT NULL,
    embedding VECTOR(1536) NOT NULL,  -- matches text-embedding-3-small dimensionality
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX document_chunks_embedding_idx
    ON document_chunks USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);
```

## Indexes
- `users.email` — unique index (login lookups).
- `agent_runs.triggered_by`, `approval_requests.agent_run_id`, `cost_logs.agent_run_id` — implicit via FK, add explicit btree indexes if query volume grows.
- `document_chunks.embedding` — IVFFlat index for approximate nearest-neighbor search (see DDL above).

## Migrations
Currently bootstrapped via `scripts/init_db.py` (`Base.metadata.create_all`) for local development. **Recommended before production**: introduce Alembic for versioned, reviewable migrations — `alembic` is already in `requirements.txt`.
