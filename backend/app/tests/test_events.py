
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database import SessionLocal
from app.models.event import Event

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_events():
    db = SessionLocal()

    db.query(Event).filter(
        Event.event_code.in_(["EVT001", "EVT002", "EVT003"])
    ).delete(synchronize_session=False)

    db.commit()
    db.close()


def test_create_event():
    response = client.post(
        "/api/events/",
        json={
            "event_code": "EVT001",
            "name": "Tech Conference",
            "venue": "Bangalore Convention Center",
            "category": "Technology",
            "event_datetime": "2027-01-15T10:00:00",
            "ticket_price": 500,
            "available_seats": 100
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["event_code"] == "EVT001"
    assert data["name"] == "Tech Conference"
    assert data["ticket_price"] == 500
    assert data["available_seats"] == 100


def test_duplicate_event_code():
    event_data = {
        "event_code": "EVT002",
        "name": "Java Conference",
        "venue": "Chennai",
        "category": "Technology",
        "event_datetime": "2027-02-15T10:00:00",
        "ticket_price": 500,
        "available_seats": 100
    }

    first_response = client.post(
        "/api/events/",
        json=event_data
    )

    second_response = client.post(
        "/api/events/",
        json=event_data
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 400
    assert second_response.json()["detail"] == "Event code already exists"


def test_create_event_with_past_date():
    response = client.post(
        "/api/events/",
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
    assert response.json()["detail"] == "Event date must be in the future"
