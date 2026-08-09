# System Architecture

## Overview
The platform is a modular monolith (not microservices) — a deliberate choice for
this stage of maturity. A single FastAPI service owns HTTP API, RBAC, and
orchestration; a Celery worker pool handles long-running/async work (agent
runs, RAG ingestion). This keeps operational complexity low while the internal
module boundaries (`agents/`, `rag/`, `mcp/`, `integrations/`) are already
extraction-ready if a component needs to become its own service later.

## High-level architecture

```mermaid
flowchart TD
    Client[Client / n8n / Webhook] --> API[FastAPI API]
    API --> Auth[Auth + RBAC]
    API --> Orchestrator[Agent Orchestrator]
    API --> RAGModule[RAG Module]
    API --> Queue[Celery Task Queue]
    Queue --> Worker[Celery Worker]
    Worker --> Orchestrator
    Orchestrator --> Agents[Research / CRM / Reporting Agents]
    Agents --> Integrations[CRM / PM / Slack / Stripe Clients]
    Agents --> LLM[LLM Providers - Claude / OpenAI]
    RAGModule --> VectorDB[(pgvector)]
    RAGModule --> LLM
    API --> DB[(PostgreSQL)]
    Worker --> DB
    API --> Redis[(Redis)]
    Worker --> Redis
    Agents -->|human approval required| ApprovalQueue[Approval Requests]
    API --> MCP[MCP Server - exposes platform tools]
    Agents -.optional.-> MCPClient[MCP Client - external tool servers]
    API --> Metrics[/Prometheus metrics/]
```

## Component responsibilities

| Component | Responsibility |
|---|---|
| `src/api` | HTTP routes, request validation, RBAC enforcement |
| `src/core` | Config, security (JWT/hashing), RBAC rules, DB session management |
| `src/agents` | Individual agent logic + orchestrator (sequencing, retries, approval gating) |
| `src/rag` | Ingestion, embeddings, vector search, grounded generation |
| `src/mcp` | MCP client (call external tool servers) and MCP server (expose this platform as tools) |
| `src/integrations` | Thin, typed clients for CRM/PM/Communication/Payments APIs |
| `src/queue` | Celery app + background tasks |
| `src/monitoring` | Cost tracking and Prometheus metrics |
| `src/models` | SQLAlchemy ORM models (source of truth for schema) |

## Why a modular monolith, not microservices
At current scale, microservices would add network hops, deployment complexity,
and distributed-tracing overhead without a corresponding benefit. The module
boundaries here map 1:1 to what would become services later (agents-service,
rag-service, integrations-service) — see `docs/deployment.md` for the scale-out path.

## Request lifecycle (agent workflow)
1. Client calls `POST /api/v1/agents/run` with a workflow name + input payload.
2. API validates RBAC (`agent:run` permission), writes an `AgentRun` row (`status=pending`), enqueues a Celery task, returns `202 Accepted` immediately.
3. Celery worker picks up the task, builds the `Orchestrator`, and runs each agent step in sequence.
4. If a step is flagged `requires_human_approval` (e.g. CRM write), the orchestrator halts and creates an `ApprovalRequest`; status becomes `awaiting_approval`.
5. An operator with `agent:approve` permission reviews and approves/rejects via `POST /api/v1/approvals/{id}/decision`.
6. On approval, the orchestrator resumes from the next step. On completion, `AgentRun.status` becomes `succeeded` or `failed`, with cost/token totals recorded.

## Assumptions
- Single-region deployment is sufficient for current scale (documented as an assumption per project engineering standard).
- PostgreSQL + pgvector is sufficient for RAG at the expected corpus size (low tens of thousands of chunks); a dedicated vector DB (Pinecone/Qdrant) is a drop-in swap via `VECTOR_STORE_PROVIDER` if scale demands it.
- Agent workflows are linear per use case shown; branching workflows should be modeled as a real LangGraph `StateGraph` reusing the same `AgentContext`.
