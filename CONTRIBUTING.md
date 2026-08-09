# Contributing

This is a personal portfolio / reference-architecture project by Sohag Gain, but contributions,
issues, and suggestions are welcome.

## Development setup
1. Fork and clone the repository
2. Create a virtual environment: `python -m venv .venv && source .venv/bin/activate`
3. Install dependencies: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and fill in required values
5. Run migrations / init DB: `python scripts/init_db.py`
6. Run the API: `uvicorn src.main:app --reload`

## Code standards
- Format with `black`, lint with `ruff`
- Type hints required on new functions
- All new endpoints require tests (unit + integration where applicable)
- No secrets, credentials, or real API keys in commits

## Commit style
Use conventional commits, e.g. `feat: add HubSpot CRM connector`, `fix: handle Slack webhook retries`.

## Pull requests
- Keep PRs scoped to a single concern
- Include/update tests
- Update relevant docs in `docs/` when behavior changes
