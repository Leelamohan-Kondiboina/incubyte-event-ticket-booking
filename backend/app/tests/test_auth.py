import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database import SessionLocal
from app.models.user import User

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_users():
    db = SessionLocal()
    db.query(User).delete()
    db.commit()
    db.close()
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_user_registration():
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Test User",
            "email": "test@example.com",
            "password": "Test@123"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Test User"
    assert data["email"] == "test@example.com"
    assert data["role"] == "customer"
    assert "password" not in data
def test_duplicate_email_registration():
    user_data = {
        "name": "Test User",
        "email": "test@example.com",
        "password": "Test@123"
    }

    first_response = client.post(
        "/api/auth/register",
        json=user_data
    )

    second_response = client.post(
        "/api/auth/register",
        json=user_data
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 400
    assert second_response.json()["detail"] == "Email already registered"