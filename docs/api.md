# API Documentation

Base URL: `http://localhost:8000/api/v1` (see `docs/deployment.md` for production URLs)

Interactive docs (FastAPI auto-generated): `GET /docs` (Swagger UI), `GET /redoc`.

All authenticated endpoints require `Authorization: Bearer <access_token>`.

---

## Auth

### `POST /auth/register`
Creates a new user (default role: `viewer`).

**Request body**
```json
{ "email": "user@example.com", "password": "min8characters" }
```
**Response `201`**
```json
{ "id": "uuid", "email": "user@example.com", "role": "viewer", "is_active": true }
```
**Errors**: `409` if email already registered.

### `POST /auth/login`
**Request body**: `{ "email": "...", "password": "..." }`
**Response `200`**
```json
{ "access_token": "...", "refresh_token": "...", "token_type": "bearer" }
```
**Errors**: `401` invalid credentials.

---

## Agents

### `POST /agents/run`
Requires permission: `agent:run` (roles: `admin`, `operator`).

**Request body**
```json
{ "workflow_name": "lead_to_report", "input_payload": { "company_name": "Acme Inc" } }
```
**Response `202`**
```json
{ "id": "uuid", "workflow_name": "lead_to_report", "status": "pending", "output_payload": null, "cost_usd": 0.0, "token_usage": 0 }
```
Poll `GET /agents/runs/{id}` for completion.

### `GET /agents/runs/{run_id}`
Requires permission: `read:only` (all roles).
**Response `200`**: `AgentRunResponse` — see schema above. `404` if not found.

---

## RAG

### `POST /rag/ingest`
Requires permission: `rag:ingest` (`admin` only by default).
```json
{ "text": "...", "metadata": { "source": "handbook.pdf" } }
```
**Response**: `{ "document_id": "...", "chunks_ingested": 12 }`

### `POST /rag/query`
Requires permission: `rag:query` (`admin`, `operator`).
```json
{ "query": "What is our refund policy?", "top_k": 5 }
```
**Response**: `{ "answer": "...", "sources": [{"document_id": "...", "score": 0.83}] }`

---

## Approvals

### `GET /approvals/pending`
Requires permission: `agent:approve`. Returns pending `ApprovalRequest` records.

### `POST /approvals/{approval_id}/decision`
```json
{ "approve": true, "notes": "Verified contact details manually." }
```
**Response**: `{ "approval_id": "...", "status": "approved" }`

---

## Webhooks (inbound, signature-verified)

### `POST /webhooks/stripe`
Header: `Stripe-Signature`. Verified against `STRIPE_WEBHOOK_SECRET`. Returns `400` on invalid signature.

### `POST /webhooks/slack`
Headers: `X-Slack-Signature`, `X-Slack-Request-Timestamp`. Verified against `SLACK_SIGNING_SECRET`.

---

## Health

### `GET /health` → `{ "status": "ok" }`
### `GET /health/ready` → `{ "status": "ready" }` (checks DB/Redis in production)

## Metrics
`GET /metrics` (root-mounted, not under `/api/v1`) — Prometheus exposition format.

## Standard error shape
```json
{ "detail": "human-readable message" }
```
Status codes used: `400` (bad request/signature), `401` (auth), `403` (RBAC), `404` (not found), `409` (conflict), `422` (validation, FastAPI default).
