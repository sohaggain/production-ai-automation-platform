# Testing Strategy

## Levels implemented
| Level | Location | What it covers |
|---|---|---|
| Unit | `tests/unit/` | Security (JWT/hashing), RBAC rules, Orchestrator control flow in isolation |
| Integration | `tests/integration/` | FastAPI routes against an in-memory SQLite DB (register/login/health) |
| End-to-end | `tests/e2e/` | Full agent workflow (research → CRM approval gate → reporting) with mocked external clients |

## Running tests
```bash
pytest --cov=src --cov-report=term-missing        # all tests + coverage
pytest tests/unit -q                                # unit only
pytest tests/e2e -q                                 # e2e only
```

## What's intentionally mocked vs. real
- **Real**: password hashing, JWT encode/decode, RBAC permission logic, orchestrator sequencing/retry/approval-gating logic, FastAPI request/response cycle.
- **Mocked**: external HTTP calls (HubSpot, Slack, Stripe, OpenAI/Anthropic) — these require live credentials and network access, which unit/CI tests should not depend on. Integration points are covered instead by keeping each `integrations/*_client.py` thin, typed, and directly testable with `unittest.mock.MagicMock` (see `tests/e2e/test_agent_flow.py`).

## AI-specific testing (recommended next step, not yet automated)
- Structured-output validation: assert LLM responses parse against the expected Pydantic schema for each agent.
- Retrieval quality: maintain a small labeled Q/A set and assert retrieved chunks contain the expected source document.
- Hallucination spot-checks: for RAG answers, assert the answer only cites indices present in `sources`.
- Agent success rate: run the full `lead_to_report` workflow against a fixture set of company names and track completion vs. failure rate over time.

## Automation/workflow edge cases to cover as the platform grows
- Duplicate webhook delivery (Stripe/Slack retry the same event) → verify idempotent handling.
- Third-party API timeout/5xx → verify `retry_with_backoff` triggers and eventually surfaces a clear failure, not a hang.
- Invalid/malformed webhook payload → verify `400`, not a `500`.
- Approval rejected → verify workflow does **not** proceed to CRM write.

## CI enforcement
`.github/workflows/ci.yml` runs lint (`ruff`), format check (`black --check`), and the full test suite with coverage against real Postgres/Redis service containers on every push/PR.
