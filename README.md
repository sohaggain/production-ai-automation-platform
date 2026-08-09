# Production AI Automation Platform

**Status: MVP / Development** — not yet deployed to a live environment. See [Project Maturity](#project-maturity) below.

An AI Agent + RAG + MCP-powered business automation platform that unifies CRM,
project management, communication, and payment workflows behind a secure,
observable, human-in-the-loop API. Built as the flagship capstone project
demonstrating end-to-end AI Automation Engineering: design, build, integrate,
automate, test, secure, deploy, and monitor.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-teal)
![LangGraph](https://img.shields.io/badge/LangGraph-compatible-purple)
![Docker](https://img.shields.io/badge/Docker-ready-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-pgvector-336791)
![License](https://img.shields.io/badge/License-MIT-green)

## Table of Contents
- [Project Overview](#project-overview)
- [Business Problem](#business-problem)
- [Solution](#solution)
- [Key Features](#key-features)
- [Use Cases](#use-cases)
- [System Architecture](#system-architecture)
- [Workflow](#workflow)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Environment Variables](#environment-variables)
- [API Documentation](#api-documentation)
- [AI / Agent / RAG / MCP Architecture](#ai--agent--rag--mcp-architecture)
- [Database Design](#database-design)
- [Screenshots](#screenshots)
- [Demo Video](#demo-video)
- [Live Demo](#live-demo)
- [Testing](#testing)
- [Security](#security)
- [Monitoring & Observability](#monitoring--observability)
- [Cost Considerations](#cost-considerations)
- [Limitations](#limitations)
- [Future Improvements](#future-improvements)
- [Troubleshooting](#troubleshooting)
- [Project Maturity](#project-maturity)
- [Author](#author)
- [License](#license)

## Project Overview
This platform is a reference implementation of a **production-grade AI automation
system**: multi-agent workflows (research → CRM → reporting), a grounded RAG
knowledge base, an MCP client/server for tool interoperability, and typed
integration layers for CRM, project management, communication, and payments —
all behind JWT auth, RBAC, human-approval gating, structured logging, and cost
tracking. It exists to prove the ability to design and build real AI
automation systems, not to follow a tutorial.

## Business Problem
Businesses running lead generation, sales follow-up, and reporting manually
across disconnected tools (spreadsheets, CRM, email, Slack) lose time to
repetitive data entry, inconsistent follow-up, and no unified audit trail of
what an "AI assistant" actually did on their behalf — a particular risk once
AI agents start writing to systems like a CRM or sending customer
communication without a human check.

## Solution
An orchestrated agent pipeline turns unstructured triggers (a new lead, a
meeting, a support ticket) into structured actions across connected business
systems, with:
- A fixed, auditable agent sequence (not a black-box autonomous loop)
- Mandatory human approval before any irreversible external write
- Full cost and token accounting per run
- A RAG layer so agents/answers are grounded in real company knowledge, with citations

## Key Features
- **Multi-agent orchestration** (Research → CRM → Reporting) with retry, timeout, and failure isolation
- **Human-in-the-loop approval** gate before any external write (e.g. CRM contact creation)
- **RAG knowledge base** with pgvector, citation-grounded answers
- **MCP client + server** for interoperability with other MCP-compatible agents/tools
- **JWT auth + RBAC** (admin / operator / viewer) enforced at the route layer
- **Typed integration layer** for HubSpot (CRM), Asana (PM), Slack (comms), Stripe (payments)
- **Signature-verified inbound webhooks** (Stripe, Slack)
- **Async execution** via Celery + Redis — API responds immediately, work happens in the background
- **Cost tracking** per LLM call, rolled up per workflow run
- **Structured logging + Prometheus metrics** for observability
- **Dockerized** (API + worker + Postgres/pgvector + Redis) with CI (lint, test, build) on every push

## Use Cases
- **Sales automation**: new lead → automated research → CRM record (operator-approved) → summary report
- **Knowledge assistant**: ingest company docs → answer employee/customer questions with citations
- **Ops automation backbone**: extend the agent roster (Sales/Email agents) to connect meetings, tasks, and notifications across Notion/Asana/Slack/Google Calendar

## System Architecture
```mermaid
flowchart TD
    Client[Client / n8n / Webhook] --> API[FastAPI API]
    API --> Auth[Auth + RBAC]
    API --> Queue[Celery Task Queue]
    Queue --> Worker[Celery Worker]
    Worker --> Orchestrator[Agent Orchestrator]
    Orchestrator --> Agents[Research / CRM / Reporting Agents]
    Agents --> Integrations[CRM / PM / Slack / Stripe Clients]
    Agents --> LLM[LLM Providers]
    API --> RAGModule[RAG Module] --> VectorDB[(pgvector)]
    API --> DB[(PostgreSQL)]
    Worker --> DB
    API --> Redis[(Redis)]
    Agents -->|requires approval| Approvals[Approval Requests]
    API --> MCP[MCP Server]
```
Full component breakdown: [`docs/architecture.md`](docs/architecture.md)

## Workflow
```text
Trigger (API call / webhook)
  ↓
Enqueue workflow (Celery)
  ↓
ResearchAgent — gather context
  ↓
CRMAgent — stage CRM write → PAUSE for human approval
  ↓ (approved)
CRMAgent — execute write → HubSpot
  ↓
ReportingAgent — summarize outcome
  ↓
AgentRun marked succeeded, cost/tokens recorded
```
Detailed workflow + failure paths: [`docs/agent-architecture.md`](docs/agent-architecture.md)

## Tech Stack
| Category | Technologies |
|---|---|
| Language | Python 3.12 |
| Backend | FastAPI, Pydantic, SQLAlchemy, Alembic |
| AI | Anthropic Claude, OpenAI (embeddings) |
| AI Engineering | LangGraph-compatible orchestration, RAG, pgvector, MCP |
| Automation | Celery, n8n-compatible webhook trigger |
| Database | PostgreSQL + pgvector, Redis |
| APIs / Integrations | HubSpot, Asana, Slack, Stripe |
| Cloud | Docker, AWS (ECS/RDS/ElastiCache reference architecture) |
| DevOps | Docker Compose, GitHub Actions CI/CD |
| Security | JWT, bcrypt, RBAC, webhook signature verification |
| Monitoring | structlog (JSON), Prometheus metrics |

## Project Structure
```text
production-ai-automation-platform/
├── src/
│   ├── main.py                # FastAPI app entrypoint
│   ├── core/                  # config, logging, security, RBAC, DB session
│   ├── models/                # SQLAlchemy ORM models
│   ├── schemas/                # Pydantic request/response schemas
│   ├── api/routes/            # auth, agents, rag, approvals, webhooks, health
│   ├── agents/                # BaseAgent, individual agents, Orchestrator
│   ├── rag/                   # ingestion, embeddings, vector store, retriever
│   ├── mcp/                   # MCP client + server
│   ├── integrations/          # CRM / PM / communication / payments clients
│   ├── queue/                 # Celery app + background tasks
│   └── monitoring/            # cost tracking + Prometheus metrics
├── tests/                     # unit / integration / e2e
├── docs/                      # architecture, API, security, deployment, etc.
├── prompts/                   # externalized, documented AI prompts
├── scripts/                   # init_db.py, seed_data.py
├── config/settings.yaml       # non-secret defaults
├── docker/                    # Dockerfile, docker-compose.yml
└── .github/workflows/ci.yml   # lint, test, build
```

## Installation
See the full guide: [`docs/setup.md`](docs/setup.md)

Quick start (Docker):
```bash
cp .env.example .env   # fill in the keys you have
docker compose -f docker/docker-compose.yml up --build
curl http://localhost:8000/api/v1/health
```

## Prerequisites
Python 3.12+, Docker + Docker Compose, and (optionally) API keys for
Anthropic/OpenAI, HubSpot, Slack, Stripe, Asana — the platform runs without
any of these configured; the relevant feature simply raises a clear
"not configured" error until you add the key.

## Environment Variables
See [`.env.example`](.env.example) for the full list, organized by category
(App, Database, Auth, AI Providers, Vector Store, CRM, Project Management,
Communication, Payments, Automation, Monitoring). Never commit a real `.env`.

## API Documentation
Full reference: [`docs/api.md`](docs/api.md). Interactive Swagger UI at `/docs` once running.

## AI / Agent / RAG / MCP Architecture
- AI strategy (prompts, guardrails, evaluation): [`docs/ai-architecture.md`](docs/ai-architecture.md)
- Agent roles, state, human approval flow: [`docs/agent-architecture.md`](docs/agent-architecture.md)
- RAG pipeline (chunking, embeddings, retrieval, citations): [`docs/rag-architecture.md`](docs/rag-architecture.md)
- MCP client/server design: [`docs/mcp-architecture.md`](docs/mcp-architecture.md)

## Database Design
Schema, ER diagram, and `document_chunks` DDL: [`docs/database-schema.md`](docs/database-schema.md)

## Screenshots
```text
docs/screenshots/01-dashboard.png            (TODO: capture after UI/demo)
docs/screenshots/02-swagger-api-docs.png     (TODO)
docs/screenshots/03-agent-run-response.png   (TODO)
docs/screenshots/04-approval-pending.png     (TODO)
docs/screenshots/05-rag-query-response.png   (TODO)
docs/screenshots/06-prometheus-metrics.png   (TODO)
```
No screenshots have been captured yet — see [Screenshot Plan](#screenshot-plan-detail) below.

## Demo Video
Demo video will be added after implementation walkthrough is recorded.

## Live Demo
Live demo: Not publicly deployed yet.

## Testing
```bash
pytest --cov=src --cov-report=term-missing
```
Full strategy: [`docs/testing.md`](docs/testing.md)

## Security
JWT auth, bcrypt hashing, RBAC, webhook signature verification, prompt-injection
mitigations, and human-approval gating on irreversible actions.
Full detail (including what is **not** yet implemented, like rate limiting):
[`docs/security.md`](docs/security.md)

## Monitoring & Observability
Structured logging (structlog), Prometheus metrics at `/metrics`, cost tracking
per LLM call. Full detail: [`docs/monitoring.md`](docs/monitoring.md)

## Cost Considerations
No invented benchmark numbers — see [`docs/cost-analysis.md`](docs/cost-analysis.md)
for how to estimate cost from your own `AgentRun`/`CostLog` data.

## Limitations
- Not yet deployed to a live environment — Docker/AWS instructions are the intended path, not a confirmed production deployment.
- No rate limiting implemented at the application layer yet.
- MCP client/server are documented skeletons pending a concrete external MCP server / activated transport.
- `PgVectorStore.upsert`/`.query` require wiring to a live Postgres connection (currently raise `NotImplementedError` with the exact SQL documented inline) — the ingestion/retrieval *pipeline* logic is complete and tested; the final DB I/O call is intentionally left for connection to your specific deployment's Postgres instance.
- Only Research/CRM/Reporting agents are implemented; Sales and Email agents from the original 5-agent scope are designed (see `docs/agent-architecture.md` → Future Improvements) but not yet coded.
- No automated AI evaluation suite yet (framework is documented in `docs/ai-architecture.md`).

## Future Improvements
- Add `SalesAgent` and `EmailAgent` to complete the full 5-agent pipeline
- Replace fixed-sequence orchestration with a real LangGraph `StateGraph` for conditional branching
- Add Alembic migrations, application-layer rate limiting, OpenTelemetry tracing
- Wire `check_cost_alert()` to a scheduled Celery beat task + Slack notification
- Add Salesforce, ClickUp, Notion, WhatsApp connectors
- Automated AI evaluation suite (structured-output validation, retrieval quality, hallucination checks)

## Troubleshooting
Common issues and fixes: [`docs/troubleshooting.md`](docs/troubleshooting.md)

## Project Maturity
**MVP / Development.** Core architecture, agent orchestration, RAG pipeline
logic, auth/RBAC, integrations, tests, and documentation are implemented and
passing. Live deployment, captured screenshots, demo video, and a wired
vector-store DB connection are the remaining steps before this could be
called "Deployed" or "Production."

## Author
**Sohag Gain**
AI Automation Engineer | AI Agent Engineer | AI Solutions Builder | Entrepreneur

- Website: https://sohaggain.com
- GitHub: https://github.com/sohaggain
- LinkedIn: https://www.linkedin.com/in/sohaggain/
- Email: sohaggain650@gmail.com

## License
MIT — see [`LICENSE`](LICENSE). Permissive license chosen to allow this to
serve openly as a portfolio/reference architecture while still requiring
attribution.
