"""
Creates all tables from SQLAlchemy models. For real migrations use Alembic
(see docs/setup.md) — this script is for quick local bootstrapping only.

Usage: python scripts/init_db.py
"""
from src.core.database import Base, engine
from src.models import agent_run, approval, cost_log, document, user  # noqa: F401 - registers models


def main():
    print(f"Creating tables at {engine.url}...")
    Base.metadata.create_all(bind=engine)
    print("Done.")


if __name__ == "__main__":
    main()
