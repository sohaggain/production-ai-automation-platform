# Deployment Guide

**Current maturity level: MVP / Development.** The instructions below describe
the intended production deployment path; this has not yet been deployed to a
live environment (see `docs/troubleshooting.md` and repo README for current status).

## Containerized deployment (any Docker host)
1. Build: `docker build -f docker/Dockerfile -t ai-automation-platform:latest .`
2. Push to a registry (ECR/Docker Hub/GHCR).
3. Provide environment variables via your platform's secret manager — never bake `.env` into the image.
4. Run `api` and `worker` as separate services/tasks pointing at managed Postgres (with pgvector) and Redis.

## Suggested AWS architecture (when scale/uptime requirements justify it)
```mermaid
flowchart LR
    Users --> ALB[Application Load Balancer]
    ALB --> ECS_API[ECS Fargate: api service]
    ECS_API --> RDS[(RDS PostgreSQL + pgvector)]
    ECS_API --> ElastiCache[(ElastiCache Redis)]
    ECS_Worker[ECS Fargate: worker service] --> RDS
    ECS_Worker --> ElastiCache
    SQS[SQS - optional durable queue] -.alternative to Redis broker.-> ECS_Worker
    ECS_API --> Secrets[AWS Secrets Manager]
    ECS_Worker --> Secrets
    CloudWatch[CloudWatch Logs + Alarms] --> ECS_API
    CloudWatch --> ECS_Worker
    S3[(S3 - document uploads)] --> ECS_API
```

- **ECS Fargate** for `api` and `worker` — no server management, scales on CPU/queue depth.
- **RDS PostgreSQL** with the `pgvector` extension enabled.
- **ElastiCache Redis** as the Celery broker/result backend.
- **Secrets Manager** for all values currently in `.env`.
- **CloudWatch** for logs (structlog JSON output in production) and alarms on error rate / queue depth.
- **API Gateway** optional in front of ALB if per-key rate limiting is needed beyond app-level limits.

## Environment configuration
Set `APP_ENV=production` — this switches `structlog` to JSON output (see `src/core/logging.py`) and disables permissive CORS (see `src/main.py`).

## Health checks
- Liveness: `GET /api/v1/health`
- Readiness: `GET /api/v1/health/ready` (extend to check DB/Redis connectivity before declaring ready)
- Dockerfile includes a `HEALTHCHECK` directive already.

## Zero-downtime deploys
Run database migrations (Alembic, once introduced beyond `scripts/init_db.py`) as a separate release step before swapping traffic to the new task definition/revision.

## Rollback strategy
Keep the previous ECS task definition revision active; rollback = point the service back at the prior revision. Database migrations should be backward-compatible for at least one release to make this safe.
