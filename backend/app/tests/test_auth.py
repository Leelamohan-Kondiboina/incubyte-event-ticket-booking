
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database import SessionLocal
from app.models.user import User

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_database():
    db = SessionLocal()

    test_emails = [
        "test@example.com",
        "login@example.com",
        "wrong@example.com",
        "fakeadmin@example.com"
    ]

    db.query(User).filter(
        User.email.in_(test_emails)
    ).delete(synchronize_session=False)

    db.commit()
    db.close()

    yield

    db = SessionLocal()

    db.query(User).filter(
        User.email.in_(test_emails)
    ).delete(synchronize_session=False)

    db.commit()
    db.close()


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


def test_user_login():
    registration_response = client.post(
        "/api/auth/register",
        json={
            "name": "Login User",
            "email": "login@example.com",
            "password": "Login@123"
        }
    )

    assert registration_response.status_code == 201

    login_response = client.post(
        "/api/auth/login",
        data={
            "username": "login@example.com",
            "password": "Login@123"
        }
    )

    assert login_response.status_code == 200
    assert "access_token" in login_response.json()
    assert login_response.json()["token_type"] == "bearer"


def test_login_with_wrong_password():
    client.post(
        "/api/auth/register",
        json={
            "name": "Wrong Password User",
            "email": "wrong@example.com",
            "password": "Correct@123"
        }
    )

    response = client.post(
        "/api/auth/login",
        data={
            "username": "wrong@example.com",
            "password": "Wrong@123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_customer_cannot_register_as_admin():
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Fake Admin",
            "email": "fakeadmin@example.com",
            "password": "Admin@123",
            "role": "admin"
        }
    )

    assert response.status_code == 201
    assert response.json()["role"] == "customer"
