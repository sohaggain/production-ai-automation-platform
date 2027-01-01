"""
Integration test against the FastAPI app using an in-memory SQLite DB.
Requires: pip install pytest-asyncio httpx (already in requirements.txt)
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.core.database import Base, get_db
from src.main import app

TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture()
def client():
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSessionLocal = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_register_and_login(client):
    register_resp = client.post("/api/v1/auth/register", json={"email": "test@example.com", "password": "password123"})
    assert register_resp.status_code == 201
    assert register_resp.json()["email"] == "test@example.com"

    login_resp = client.post("/api/v1/auth/login", json={"email": "test@example.com", "password": "password123"})
    assert login_resp.status_code == 200
    assert "access_token" in login_resp.json()


def test_login_fails_with_wrong_password(client):
    client.post("/api/v1/auth/register", json={"email": "user2@example.com", "password": "password123"})
    resp = client.post("/api/v1/auth/login", json={"email": "user2@example.com", "password": "wrongpass"})
    assert resp.status_code == 401


def test_health_check(client):
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}
