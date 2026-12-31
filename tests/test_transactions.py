import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

TEST_DB_URL = "sqlite:///./test_expense_tracker.db"
test_engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def reset_db():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="session", autouse=True)
def cleanup_db_file():
    yield
    test_engine.dispose()
    if os.path.exists("test_expense_tracker.db"):
        os.remove("test_expense_tracker.db")


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def auth_headers(client):
    client.post(
        "/auth/register",
        json={
            "username": "naim",
            "email": "naim@example.com",
            "password": "secret123",
        },
    )
    res = client.post(
        "/auth/login",
        data={"username": "naim", "password": "secret123"},
    )
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_create_transaction(client, auth_headers):
    payload = {
        "title": "Grocery Shopping",
        "amount": 1250.5,
        "type": "expense",
        "category": "Food",
        "date": "2026-03-10",
    }
    res = client.post("/transactions", json=payload, headers=auth_headers)
    assert res.status_code == 201
    data = res.json()
    assert data["title"] == "Grocery Shopping"
    assert data["amount"] == 1250.5
    assert data["type"] == "expense"
    assert data["category"] == "Food"


def test_get_transactions(client, auth_headers):
    client.post(
        "/transactions",
        json={
            "title": "Freelance Payment",
            "amount": 15000,
            "type": "income",
            "category": "Salary",
            "date": "2026-03-01",
        },
        headers=auth_headers,
    )
    client.post(
        "/transactions",
        json={
            "title": "Lunch",
            "amount": 350,
            "type": "expense",
            "category": "Food",
            "date": "2026-03-02",
        },
        headers=auth_headers,
    )

    res = client.get("/transactions", headers=auth_headers)
    assert res.status_code == 200
    items = res.json()
    assert len(items) == 2


def test_get_specific_transaction(client, auth_headers):
    created = client.post(
        "/transactions",
        json={
            "title": "Internet Bill",
            "amount": 1000,
            "type": "expense",
            "category": "Utilities",
            "date": "2026-03-05",
        },
        headers=auth_headers,
    ).json()

    res = client.get(f"/transactions/{created['id']}", headers=auth_headers)
    assert res.status_code == 200
    assert res.json()["title"] == "Internet Bill"

    missing = client.get("/transactions/9999", headers=auth_headers)
    assert missing.status_code == 404


def test_update_transaction(client, auth_headers):
    created = client.post(
        "/transactions",
        json={
            "title": "Coffee",
            "amount": 200,
            "type": "expense",
            "category": "Food",
            "date": "2026-03-06",
        },
        headers=auth_headers,
    ).json()

    updated_payload = {
        "title": "Coffee and Snacks",
        "amount": 450,
        "type": "expense",
        "category": "Food",
        "date": "2026-03-06",
    }
    res = client.put(
        f"/transactions/{created['id']}",
        json=updated_payload,
        headers=auth_headers,
    )
    assert res.status_code == 200
    assert res.json()["title"] == "Coffee and Snacks"
    assert res.json()["amount"] == 450


def test_delete_transaction(client, auth_headers):
    created = client.post(
        "/transactions",
        json={
            "title": "Bus Ticket",
            "amount": 120,
            "type": "expense",
            "category": "Transport",
            "date": "2026-03-07",
        },
        headers=auth_headers,
    ).json()

    res = client.delete(f"/transactions/{created['id']}", headers=auth_headers)
    assert res.status_code == 200

    check = client.get(f"/transactions/{created['id']}", headers=auth_headers)
    assert check.status_code == 404
