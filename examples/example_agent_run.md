# Example: Triggering the `lead_to_report` Workflow

## 1. Register and log in
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"operator@example.com","password":"SecurePass123"}'

curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"operator@example.com","password":"SecurePass123"}'
# → { "access_token": "...", "refresh_token": "...", "token_type": "bearer" }
```
Note: a newly registered user has role `viewer` by default. Promote to
`operator` via a direct DB update (`scripts/seed_data.py` shows the pattern)
to run agent workflows — a `PATCH /users/{id}` admin endpoint is a documented
future improvement.

## 2. Trigger the workflow
```bash
curl -X POST http://localhost:8000/api/v1/agents/run \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"workflow_name":"lead_to_report","input_payload":{"company_name":"Acme Inc"}}'
# → { "id": "<run_id>", "status": "pending", ... }
```

## 3. Poll for status
```bash
curl http://localhost:8000/api/v1/agents/runs/<run_id> \
  -H "Authorization: Bearer <access_token>"
# → status becomes "awaiting_approval" once ResearchAgent completes and
#   CRMAgent stages its write
```

## 4. Review and approve the pending CRM action
```bash
curl http://localhost:8000/api/v1/approvals/pending \
  -H "Authorization: Bearer <access_token>"

curl -X POST http://localhost:8000/api/v1/approvals/<approval_id>/decision \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"approve": true, "notes": "Verified company details."}'
```

## 5. Final result
Polling `GET /agents/runs/<run_id>` again shows `status: succeeded`, with
`output_payload` containing the `ReportingAgent` summary and `cost_usd` /
`token_usage` populated from the run.
