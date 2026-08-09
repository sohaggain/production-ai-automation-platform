# Monitoring & Observability

## Logging
- Structured logging via `structlog` (`src/core/logging.py`).
- **Development**: human-readable console output.
- **Production** (`APP_ENV=production`): JSON output, suitable for CloudWatch/ELK ingestion.
- Every agent step logs `agent_step_start` / `agent_step_end` with `run_id`, token usage, and cost — every orchestrator transition logs `workflow_paused_for_approval`, `workflow_step_failed`, or `workflow_succeeded`.

## Metrics (Prometheus)
Exposed at `GET /metrics` (`src/monitoring/metrics.py`, mounted in `src/main.py`):
- `agent_runs_total{workflow_name, status}` — counter
- `agent_run_duration_seconds{workflow_name}` — histogram
- `integration_errors_total{provider}` — counter
- `llm_tokens_total{model, direction}` — counter

Wire these into a Grafana dashboard with panels for: run success rate, p50/p95 workflow duration, integration error rate by provider, and token spend trend.

## Cost tracking
- `src/monitoring/cost_tracker.py::estimate_cost()` computes per-call cost from a maintained pricing table (`TOKEN_PRICING`) — **update this table when providers change pricing; never let it silently go stale**.
- `check_cost_alert()` compares cumulative cost against `COST_ALERT_THRESHOLD_USD` (`.env`) and returns a boolean an operator can wire to a Slack notification via `SlackClient.post_message`.
- Per-call cost entries persist to `cost_logs` (finer-grained) and roll up into `agent_runs.cost_usd`.

## Tracing
Not yet implemented. **Recommended**: OpenTelemetry auto-instrumentation for FastAPI + Celery + httpx, exported to your APM of choice, to trace a request end-to-end through the async workflow boundary (API → Celery → agent steps → external API calls).

## Alerting (recommended wiring, not yet automated)
- Cost threshold exceeded → Slack notification.
- `integration_errors_total` rate spike → PagerDuty/Slack alert.
- Celery queue depth growing unbounded → indicates worker outage, alert on it.

## What is honestly NOT yet implemented
- No live dashboards are deployed (Prometheus/Grafana config is not included — only the metrics endpoint they'd scrape).
- No distributed tracing.
- No automated cost-alert delivery (the check function exists; nothing calls it on a schedule yet).
