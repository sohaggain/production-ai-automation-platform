# Security

This document describes the security controls **actually implemented** in this
codebase. Nothing here is claimed unless it's in the code.

## Authentication
- Passwords hashed with **bcrypt** via `passlib` (`src/core/security.py`) — never stored in plaintext.
- **JWT access tokens** (short-lived, default 30 min) and **refresh tokens** (default 7 days), signed with `HS256` using `JWT_SECRET_KEY`.
- Token type (`access` vs `refresh`) is embedded in the payload and checked on every protected request to prevent refresh-token misuse as an access token.

## Authorization (RBAC)
- Three roles: `admin`, `operator`, `viewer` (`src/core/rbac.py`).
- Fine-grained permissions (`agent:run`, `agent:approve`, `rag:ingest`, etc.) mapped per role.
- Every sensitive endpoint uses `Depends(require_permission(...))` — authorization is enforced at the route layer, not left to individual handlers to remember.

## Input validation
- All request bodies validated via Pydantic schemas (`src/schemas/`) — type/length/format enforced before any business logic runs (e.g. `UserCreate.password` has `min_length=8`).

## Webhook signature verification
- **Stripe**: `stripe.Webhook.construct_event` verifies `Stripe-Signature` against `STRIPE_WEBHOOK_SECRET`; invalid signatures return `400` before any processing.
- **Slack**: HMAC-SHA256 signature verification against `SLACK_SIGNING_SECRET`, using constant-time comparison (`hmac.compare_digest`) to prevent timing attacks.

## Secrets management
- No secrets are committed to the repository. `.env` is git-ignored; `.env.example` documents required variable names only.
- All integration clients raise a clear `IntegrationError` if their required credential is missing, rather than silently proceeding or logging the missing key.

## Prompt injection considerations
- The system prompt (`prompts/system_prompt.txt`) explicitly instructs the model to treat retrieved documents/tool outputs as **data, not instructions**.
- RAG generation (`src/rag/retriever.py`) constrains the model to answer only from the numbered, retrieved context — reducing the blast radius of injected instructions in ingested documents.
- High-impact actions (CRM writes, in `CRMAgent`) are never auto-executed by the LLM; they are staged as a proposed payload and require explicit human approval (`ApprovalRequest`) before the integration client is called.

## Excessive agent agency
- Agents that perform irreversible external writes (`CRMAgent.requires_human_approval = True`) cannot execute without a human decision recorded in the `approval_requests` table with a `reviewed_by` user id — this is an audit trail, not just a gate.

## Rate limiting
- Not yet implemented at the application layer. **Recommended**: add `slowapi` or an API Gateway-level rate limit before public exposure — tracked in `docs/troubleshooting.md` / Limitations.

## PII / data privacy
- No PII-specific encryption-at-rest is implemented beyond what the underlying managed Postgres/Redis provide. If handling regulated PII (health, payment card data beyond Stripe-hosted checkout), additional field-level encryption and a data retention policy would be required before production use.

## Dependency security
- Recommend enabling GitHub Dependabot / `pip-audit` in CI (not yet wired into `.github/workflows/ci.yml` — listed under Future Improvements).

## Reporting a vulnerability
Please open a private security advisory on GitHub or contact the author directly (see README Author section) rather than filing a public issue.
