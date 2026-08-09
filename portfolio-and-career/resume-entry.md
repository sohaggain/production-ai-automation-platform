# Resume Project Entry

### Production AI Automation Platform
Multi-agent business automation platform with RAG, MCP, and human-in-the-loop AI governance.

- Designed and built a modular multi-agent orchestration system (FastAPI + Celery + LangGraph-compatible state model) that sequences research, CRM, and reporting agents with retry logic, failure isolation, and mandatory human approval before any irreversible external write.
- Implemented a RAG knowledge-base pipeline (chunking, embeddings, PostgreSQL/pgvector similarity search, citation-grounded generation) to ground AI answers in real source documents and reduce hallucination.
- Built an MCP client/server layer so the platform can both consume external MCP tool servers and expose its own agent/RAG capabilities as MCP tools for other AI clients.
- Engineered JWT authentication and role-based access control (admin/operator/viewer) enforced at the route layer, plus signature-verified Stripe/Slack webhooks and per-call LLM cost tracking.
- Established a full CI/CD pipeline (GitHub Actions: lint, format check, test with coverage, Docker build) and containerized the API, worker, PostgreSQL/pgvector, and Redis services with Docker Compose.
- Wrote unit, integration, and end-to-end tests covering auth, RBAC, and the full agent approval-gated workflow.
