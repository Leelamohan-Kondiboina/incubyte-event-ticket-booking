
from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database import SessionLocal
from app.models.event import Event
from app.models.user import User
from app.routers.auth import pwd_context

client = TestClient(app)


def future_date(days=30):
    return (datetime.now() + timedelta(days=days)).isoformat()


@pytest.fixture(autouse=True)
def clean_database():
    db = SessionLocal()

    db.query(Event).filter(
        Event.event_code.in_([
            "EVT001", "EVT002", "EVT003",
            "EVT004", "EVT005", "EVT006",
            "EVT007", "EVT008"
        ])
    ).delete(synchronize_session=False)

    db.query(User).filter(
        User.email.in_([
            "testadmin@example.com",
            "testcustomer@example.com"
        ])
    ).delete(synchronize_session=False)

    db.commit()
    db.close()


@pytest.fixture
def admin_token():
    db = SessionLocal()

    admin = User(
        name="Test Admin",
        email="testadmin@example.com",
        password=pwd_context.hash("Admin@123"),
        role="admin"
    )

    db.add(admin)
    db.commit()
    db.close()

    response = client.post(
        "/api/auth/login",
        data={
            "username": "testadmin@example.com",
            "password": "Admin@123"
        }
    )

    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture
def customer_token():
    client.post(
        "/api/auth/register",
        json={
            "name": "Test Customer",
            "email": "testcustomer@example.com",
            "password": "Customer@123"
        }
    )

    response = client.post(
        "/api/auth/login",
        data={
            "username": "testcustomer@example.com",
            "password": "Customer@123"
        }
    )

    assert response.status_code == 200
    return response.json()["access_token"]


def test_create_event(admin_token):
    response = client.post(
        "/api/events/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "EVT001",
            "name": "Tech Conference",
            "venue": "Bangalore Convention Center",
            "category": "Technology",
            "event_datetime": future_date(),
            "ticket_price": 500,
            "available_seats": 100
        }
    )

    assert response.status_code == 201
    assert response.json()["event_code"] == "EVT001"


def test_duplicate_event_code(admin_token):
    event_data = {
        "event_code": "EVT002",
        "name": "Java Conference",
        "venue": "Chennai",
        "category": "Technology",
        "event_datetime": future_date(),
        "ticket_price": 500,
        "available_seats": 100
    }

    headers = {"Authorization": f"Bearer {admin_token}"}

    first = client.post("/api/events/", json=event_data, headers=headers)
    second = client.post("/api/events/", json=event_data, headers=headers)

    assert first.status_code == 201
    assert second.status_code == 400


def test_create_event_with_past_date(admin_token):
    response = client.post(
        "/api/events/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "EVT003",
            "name": "Past Conference",
            "venue": "Hyderabad",
            "category": "Technology",
            "event_datetime": "2020-01-01T10:00:00",
            "ticket_price": 500,
            "available_seats": 100
        }
    )

    assert response.status_code == 400


def test_list_upcoming_events():
    response = client.get("/api/events/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_search_events_by_category(admin_token):
    response = client.post(
        "/api/events/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "EVT004",
            "name": "Python Conference",
            "venue": "Bangalore",
            "category": "Technology",
            "event_datetime": future_date(),
            "ticket_price": 600,
            "available_seats": 80
        }
    )

    assert response.status_code == 201

    result = client.get(
        "/api/events/",
        params={"category": "Technology"}
    )

    assert any(
        event["event_code"] == "EVT004"
        for event in result.json()
    )


def test_search_events_by_name(admin_token):
    response = client.post(
        "/api/events/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "EVT004",
            "name": "Python Conference",
            "venue": "Bangalore",
            "category": "Technology",
            "event_datetime": future_date(),
            "ticket_price": 600,
            "available_seats": 80
        }
    )

    assert response.status_code == 201

    result = client.get(
        "/api/events/",
        params={"search": "Python Conference"}
    )

    assert any(
        event["event_code"] == "EVT004"
        for event in result.json()
    )


def test_search_events_by_venue(admin_token):
    response = client.post(
        "/api/events/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "EVT005",
            "name": "Java Conference",
            "venue": "Bangalore",
            "category": "Technology",
            "event_datetime": future_date(),
            "ticket_price": 500,
            "available_seats": 100
        }
    )

    assert response.status_code == 201

    result = client.get(
        "/api/events/",
        params={"search": "Bangalore"}
    )

    assert any(
        event["event_code"] == "EVT005"
        for event in result.json()
    )


def test_create_event_without_token():
    response = client.post(
        "/api/events/",
        json={
            "event_code": "EVT006",
            "name": "Admin Test Event",
            "venue": "Bangalore",
            "category": "Technology",
            "event_datetime": future_date(),
            "ticket_price": 500,
            "available_seats": 100
        }
    )

    assert response.status_code == 401


def test_customer_cannot_create_event(customer_token):
    response = client.post(
        "/api/events/",
        headers={"Authorization": f"Bearer {customer_token}"},
        json={
            "event_code": "EVT006",
            "name": "Customer Test Event",
            "venue": "Bangalore",
            "category": "Technology",
            "event_datetime": future_date(),
            "ticket_price": 500,
            "available_seats": 100
        }
    )

    assert response.status_code == 403


def test_update_event(admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}

    create_response = client.post(
        "/api/events/",
        headers=headers,
        json={
            "event_code": "EVT007",
            "name": "Original Conference",
            "venue": "Bangalore",
            "category": "Technology",
            "event_datetime": future_date(),
            "ticket_price": 500,
            "available_seats": 100
        }
    )

    assert create_response.status_code == 201

    event_id = create_response.json()["id"]

    update_response = client.put(
        f"/api/events/{event_id}",
        headers=headers,
        json={
            "name": "Updated Conference",
            "venue": "Hyderabad",
            "category": "Technology",
            "event_datetime": future_date(35),
            "ticket_price": 700,
            "available_seats": 150
        }
    )

    assert update_response.status_code == 200
    assert update_response.json()["name"] == "Updated Conference"
    assert update_response.json()["venue"] == "Hyderabad"
    assert update_response.json()["ticket_price"] == 700
    assert update_response.json()["available_seats"] == 150


def test_delete_event(admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}

    create_response = client.post(
        "/api/events/",
        headers=headers,
        json={
            "event_code": "EVT008",
            "name": "Delete Test Event",
            "venue": "Bangalore",
            "category": "Technology",
            "event_datetime": future_date(),
            "ticket_price": 500,
            "available_seats": 100
        }
    )

    assert create_response.status_code == 201

    event_id = create_response.json()["id"]

    delete_response = client.delete(
        f"/api/events/{event_id}",
        headers=headers
    )

    assert delete_response.status_code == 200
    assert delete_response.json()["message"] == "Event deleted successfully"
