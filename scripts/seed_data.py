"""
Seeds a default admin user for local development.
Usage: python scripts/seed_data.py
"""
from src.core.database import SessionLocal
from src.core.security import hash_password
from src.models.user import User


def main():
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.email == "admin@sohaggain.com").first()
        if existing:
            print("Admin user already exists.")
            return
        admin = User(email="admin@sohaggain.com", hashed_password=hash_password("ChangeMe123!"), role="admin")
        db.add(admin)
        db.commit()
        print("Seeded admin user: admin@sohaggain.com / ChangeMe123! (change immediately)")
    finally:
        db.close()


if __name__ == "__main__":
    main()
