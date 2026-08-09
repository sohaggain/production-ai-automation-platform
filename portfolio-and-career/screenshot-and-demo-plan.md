# Screenshot Plan

Capture these after running the platform locally (`docker compose up`) and
exercising the endpoints per `examples/example_agent_run.md`. Save into
`docs/screenshots/` using these exact filenames (already referenced in the README):

```text
01-dashboard.png              # If/when a frontend dashboard is built; otherwise skip or replace with Swagger UI home
02-swagger-api-docs.png       # GET /docs — full endpoint list
03-agent-run-response.png     # POST /agents/run response (status: pending)
04-approval-pending.png       # GET /approvals/pending showing a staged CRM write
05-rag-query-response.png     # POST /rag/query response with answer + sources
06-prometheus-metrics.png     # GET /metrics raw output or a Grafana panel
```

Do not mark these as done in the README until actually captured — the README
currently lists them as `(TODO)`.

# Demo Video Script (target: 3–4 minutes, flagship project)

### 0:00–0:20 — Problem
"Teams automating leads/CRM with AI often have no audit trail or approval
step before the AI writes to a live system. This platform fixes that."

### 0:20–0:50 — Architecture
Show the `docs/architecture.md` Mermaid diagram. Narrate: FastAPI API →
Celery worker → agent orchestrator → integrations, with Postgres/pgvector
for RAG and Redis for the task queue.

### 0:50–2:30 — Live demo
1. `docker compose up` — show containers starting.
2. Register + log in via `/docs` Swagger UI.
3. Trigger `POST /agents/run` with a sample company — show `202 pending`.
4. Poll the run — show `status: awaiting_approval`.
5. Show the pending approval via `GET /approvals/pending`.
6. Approve it — show the run complete with `output_payload` and `cost_usd` populated.
7. Run a `POST /rag/query` against a pre-ingested doc — show cited answer.

### 2:30–3:10 — Technology
Call out: FastAPI + Celery async design, RBAC enforcement, webhook signature
verification, pgvector RAG, MCP client/server layer, Prometheus metrics.

### 3:10–3:40 — Business value
"This is designed to cut manual lead-research and CRM-entry time while
keeping a human explicitly in control of every external write — AI-speed
research, human-controlled execution."

### 3:40–4:00 — Close
Point to GitHub repo, docs folder, and portfolio page for anyone who wants to dig into the architecture.
