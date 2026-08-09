# Troubleshooting

## `RuntimeError: OPENAI_API_KEY is not configured`
You called an embedding/RAG endpoint without setting `OPENAI_API_KEY` in `.env`. Add the key and restart the API/worker process.

## `IntegrationError: [hubspot] HUBSPOT_ACCESS_TOKEN is not configured.`
The CRM agent tried to build request headers before a token was set. This is expected — set `HUBSPOT_ACCESS_TOKEN` in `.env` if you intend to use the live HubSpot integration; otherwise the CRM step will always fail at the approval-execution stage.

## `401 Unauthorized` on protected endpoints
- Confirm you're sending `Authorization: Bearer <access_token>`, not the refresh token.
- Access tokens expire after `ACCESS_TOKEN_EXPIRE_MINUTES` (default 30) — log in again to get a fresh one.

## `403 Forbidden`
Your user's role lacks the required permission for that endpoint. See `docs/security.md` → RBAC, and `src/core/rbac.py` for the permission matrix. An `admin` can adjust roles via the (not-yet-exposed) user management endpoint — currently role changes require a direct DB update via `scripts/seed_data.py`-style scripting.

## Celery tasks never complete
- Confirm `redis` is reachable at `REDIS_URL` and a worker process is actually running: `celery -A src.queue.celery_app worker --loglevel=info`.
- Check worker logs for `workflow_task_failed` — tasks retry up to 3 times with a 30s delay before giving up.

## `pgvector` extension errors
Run `CREATE EXTENSION IF NOT EXISTS vector;` on your target database, or use the provided `pgvector/pgvector:pg16` Docker image which has it pre-installed.

## Stripe/Slack webhook returns 400
Signature verification failed — confirm `STRIPE_WEBHOOK_SECRET` / `SLACK_SIGNING_SECRET` match what's configured in the respective dashboard for this endpoint's URL.

## Tests fail locally but pass in CI (or vice versa)
Integration tests use an isolated in-memory SQLite DB by default and don't require a running Postgres instance — if you've changed `tests/integration/test_auth_api.py` to hit a real DB, ensure `DATABASE_URL` matches a reachable instance.
