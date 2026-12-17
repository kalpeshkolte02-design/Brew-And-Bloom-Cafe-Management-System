"""Pytest fixtures configuring an isolated SQLite test database for FastAPI TestClient."""
import os
import pytest

os.environ["DATABASE_URL"] = "sqlite:///./test_brew_and_bloom.db"
os.environ["SECRET_KEY"] = "test-secret-key-1234567890"

from fastapi.testclient import TestClient
from backend.database.connection import Base, engine
from backend.database.init_db import seed_database
from backend.main import app


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    seed_database()
    yield
    Base.metadata.drop_all(bind=engine)
    if os.path.exists("test_brew_and_bloom.db"):
        os.remove("test_brew_and_bloom.db")


@pytest.fixture()
def client():
    return TestClient(app)


def get_auth_headers(client: TestClient, email: str, password: str) -> dict:
    resp = client.post("/api/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
