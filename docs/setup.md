# Setup Guide

## Prerequisites
- Python 3.12+
- Docker + Docker Compose (recommended path)
- PostgreSQL 16 with the `pgvector` extension (provided automatically by Docker Compose)
- Redis 7+
- API keys for any providers you intend to use (OpenAI/Anthropic, HubSpot, Slack, Stripe, Asana) — all optional individually; the app runs with none configured, those features simply raise a clear "not configured" error when called.

## Option A — Docker Compose (recommended)
```bash
git clone <YOUR_GITHUB_URL>/production-ai-automation-platform.git
cd production-ai-automation-platform
cp .env.example .env   # fill in the keys you have; leave others blank
docker compose -f docker/docker-compose.yml up --build
```
This starts: `api` (port 8000), `worker` (Celery), `db` (Postgres+pgvector), `redis`.

## Option B — Local Python environment
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Start Postgres + Redis yourself, or point DATABASE_URL/REDIS_URL at hosted instances
python scripts/init_db.py
python scripts/seed_data.py   # creates admin@sohaggain.com / ChangeMe123!
uvicorn src.main:app --reload
```

## Verify it's running
```bash
curl http://localhost:8000/api/v1/health
# {"status":"ok"}
```
Open `http://localhost:8000/docs` for interactive Swagger UI.

## Running the background worker (local mode)
```bash
celery -A src.queue.celery_app worker --loglevel=info
```

## Running tests
```bash
pytest --cov=src --cov-report=term-missing
```

## Enabling the pgvector extension (if not using the provided Docker image)
```sql
CREATE EXTENSION IF NOT EXISTS vector;
```
See `docs/database-schema.md` for the full `document_chunks` table DDL.
