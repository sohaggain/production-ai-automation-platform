# Interview Preparation — Production AI Automation Platform

## Project-Specific Questions

**1. Walk me through what happens when a client calls `POST /agents/run`.**
The API validates the `agent:run` RBAC permission, writes a `pending` `AgentRun` row for audit purposes, enqueues a Celery task, and returns `202 Accepted` immediately — the actual agent execution happens asynchronously in a worker process so the client isn't blocked on LLM latency.

**2. Why does the CRM step pause the workflow instead of just writing to HubSpot directly?**
Any irreversible external write (creating/updating a live CRM record) is flagged `requires_human_approval = True` on the agent. The agent stages the payload in `AgentContext.data` and sets `requires_approval`, and the orchestrator halts — the actual HubSpot call only happens in `execute_after_approval()`, called after an operator with `agent:approve` permission reviews it.

**3. How is state shared between agents?**
A single `AgentContext` dataclass (`run_id`, `data` dict, token/cost totals, approval flags) is passed through each agent in sequence — each agent reads keys written by prior agents. It's intentionally shaped to be LangGraph-state-compatible so the fixed sequence can be swapped for a real branching `StateGraph` later.

**4. Why FastAPI + Celery instead of doing everything synchronously?**
Agent workflows call LLMs and external APIs with unpredictable latency; blocking the HTTP request on that would risk client timeouts and tie up API workers. Celery decouples "accept the request" from "do the work," and lets the API scale independently from execution throughput.

**5. What's actually tested vs. mocked?**
Real: password hashing, JWT encode/decode, RBAC logic, orchestrator control flow (success/failure/approval-pause paths), FastAPI request/response cycle against an in-memory SQLite DB. Mocked: external HTTP calls (HubSpot, Slack, Stripe, LLM providers) — they require live credentials/network and shouldn't gate CI.

**6. Why pgvector instead of a dedicated vector database?**
At the expected corpus size (low tens of thousands of chunks), one database (Postgres) is simpler to operate than two. `VECTOR_STORE_PROVIDER` makes Pinecone/Qdrant a drop-in swap if scale or query-latency requirements later justify a dedicated vector store.

**7. How do you prevent duplicate agent runs from a retried webhook?**
The design uses a deterministic `run_id` and an `AgentRun` row created before the Celery task is enqueued — checking for an existing row with that id before starting execution (documented, not yet enforced everywhere) prevents double-execution from a redelivered event.

**8. What happens if an agent step fails after all retries?**
`retry_with_backoff` retries up to 3 times with exponential backoff; if it still fails, the orchestrator catches the exception, logs `workflow_step_failed`, and returns `status="failed"` with the error captured — it does not continue to a later step with incomplete state.

**9. How would you extend this to the full 5-agent pipeline (adding Sales and Email agents)?**
Implement `SalesAgent`/`EmailAgent` as new `BaseAgent` subclasses, insert them into the `steps` list in `build_lead_to_report_workflow()` (or a new builder function), and flag `EmailAgent.requires_human_approval = True` since sending customer communication is another irreversible external action.

**10. Why keep prompts in separate `.txt` files instead of inline in code?**
So they can be reviewed, versioned, and iterated on without a code deploy, and so non-engineers (or an eval pipeline) can inspect exactly what instruction the model receives per agent.

## Architecture Questions

**11. Why a modular monolith instead of microservices?**
At this stage, microservices add network hops and deployment complexity without a corresponding benefit. The module boundaries (`agents/`, `rag/`, `integrations/`) already map to what would become separate services later — it's a monolith with service-shaped seams, not a ball of mud.

**12. How does the platform stay extensible to new integrations (e.g. Salesforce)?**
Every integration client extends `BaseIntegration`, which centralizes HTTP error handling, timeout, and logging. Adding Salesforce means writing one new thin client class, not touching orchestration logic.

**13. How does RBAC get enforced — trust the client or the server?**
Entirely server-side. Every sensitive route uses `Depends(require_permission(...))`, which decodes the JWT, loads the user, and checks their role against a permission map (`src/core/rbac.py`) — nothing about authorization is inferred from client-supplied data.

**14. What's the data flow for a RAG query end-to-end?**
Query → embed via `OpenAIEmbeddingProvider` → cosine-similarity search in pgvector (`document_chunks`) → top-k chunks numbered into a prompt → Claude generates an answer constrained to cite only those numbered chunks → API returns `{answer, sources}`.

**15. How would you scale the worker layer if workflow volume grew 10x?**
Celery workers scale horizontally (more worker processes/containers, same broker) — no code changes required. If Redis-as-broker becomes a bottleneck, swap to SQS (already noted in the AWS reference architecture) for a more durable, horizontally-scalable queue.

## AI / Automation Questions

**16. How do you control hallucination in the RAG pipeline?**
The generation prompt restricts the model to the retrieved, numbered context only and explicitly instructs it to say when the answer isn't present — plus citations let a human verify the answer against the actual source.

**17. How do you prevent prompt injection from ingested documents?**
The system prompt explicitly tells the model to treat retrieved/tool content as data, not instructions. Additionally, no agent auto-executes an external write based on LLM output alone — the human approval gate is the structural backstop even if a prompt injection succeeded in influencing generation.

**18. Why is agent planning fixed/linear instead of LLM-driven dynamic planning?**
The business process (research → CRM → report) is well-defined and doesn't benefit from the LLM deciding the next step — a fixed graph is simpler, cheaper, more testable, and more predictable for a business-critical CRM write than a fully autonomous planner.

**19. How is LLM cost tracked and controlled?**
Per-call cost is estimated from token counts against a maintained pricing table (`cost_tracker.py`), persisted to `cost_logs` and rolled up into `agent_runs.cost_usd`. `check_cost_alert()` provides a hook to fire a warning once cumulative spend crosses a configurable threshold.

**20. How would you evaluate agent quality over time?**
Maintain a labeled eval set per agent (input → expected output shape/facts), run it in CI on prompt changes, and track success/failure rate and average cost per run using the existing `AgentRun` audit table — documented in `docs/ai-architecture.md` as a near-term addition.

## Security Questions

**21. How are webhooks secured?**
Stripe webhooks are verified via `stripe.Webhook.construct_event` against `STRIPE_WEBHOOK_SECRET`; Slack webhooks via HMAC-SHA256 signature comparison using `hmac.compare_digest` (constant-time, to avoid timing attacks) against `SLACK_SIGNING_SECRET`. Both reject with `400` before any payload is processed.

**22. How are passwords and tokens handled?**
Passwords are hashed with bcrypt (never stored/logged in plaintext); JWTs are signed (`HS256`) with a distinct `JWT_SECRET_KEY`, short-lived (30 min access token default), and carry a `type` claim so a refresh token can't be replayed as an access token.

**23. What's not yet secured that you'd flag before production?**
No application-layer rate limiting yet (documented explicitly in `docs/security.md`), and the MCP server skeleton doesn't yet enforce per-connection auth — both called out as required before public exposure.

**24. How do you keep secrets out of the codebase?**
`.env` is git-ignored; `.env.example` documents variable names only. Every integration client raises a clear error if its credential is missing rather than defaulting to an insecure fallback or logging the missing value.

**25. How would you handle PII if this expanded to store customer health or payment data?**
Flagged explicitly as a gap in `docs/security.md` — would require field-level encryption at rest and a documented data retention policy beyond what managed Postgres/Redis provide by default before handling regulated PII.

## Failure / Scalability Questions

**26. What happens if HubSpot's API is down when the CRM agent tries to execute?**
The integration client raises `IntegrationError` after `httpx` surfaces the failure; `retry_with_backoff` retries with exponential delay, and if it still fails, the orchestrator marks the run `failed` with the error captured — it doesn't silently mark the CRM write as successful.

**27. How do you avoid a single slow agent blocking the whole system?**
Each workflow run executes in its own Celery task on a worker process; slow/long-running LLM calls in one run don't block the API or other concurrent workflow runs, only that specific run's own task.

**28. What's your rollback strategy for a bad deploy?**
Keep the previous container/task-definition revision active and swap traffic back to it; database migrations (once on Alembic) should stay backward-compatible for at least one release to make that safe.

**29. How would this handle a sudden 10x spike in inbound leads?**
Celery workers scale horizontally without code change; if Redis-as-broker saturates, swap to SQS. The API layer itself is stateless and can scale behind the load balancer independently.

**30. What's the biggest scalability risk in the current design?**
The IVFFlat pgvector index and single Postgres instance for both relational and vector data — fine at current scale, but a corpus/query-volume growth point where migrating to a dedicated vector DB (already supported via `VECTOR_STORE_PROVIDER`) would be the next step.
