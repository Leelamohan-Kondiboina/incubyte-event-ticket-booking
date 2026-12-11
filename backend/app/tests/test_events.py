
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
        Event.event_code.in_(
            ["EVT001", "EVT002", "EVT003", "EVT004", "EVT005"]
        )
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

    first_response = client.post("/api/events/", json=event_data)
    second_response = client.post("/api/events/", json=event_data)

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


def test_list_upcoming_events():
    response = client.get("/api/events/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)
def test_search_events_by_category():
    event_data = {
        "event_code": "EVT004",
        "name": "Python Conference",
        "venue": "Bangalore",
        "category": "Technology",
        "event_datetime": "2027-03-15T10:00:00",
        "ticket_price": 600,
        "available_seats": 80
    }

    create_response = client.post(
        "/api/events/",
        json=event_data
    )

    assert create_response.status_code == 201

    response = client.get(
        "/api/events/",
        params={"category": "Technology"}
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) >= 1

    assert any(
        event["event_code"] == "EVT004"
        for event in data
    )
def test_search_events_by_name():
    event_data = {
        "event_code": "EVT004",
        "name": "Python Conference",
        "venue": "Bangalore",
        "category": "Technology",
        "event_datetime": "2027-03-15T10:00:00",
        "ticket_price": 600,
        "available_seats": 80
    }

    create_response = client.post(
        "/api/events/",
        json=event_data
    )

    assert create_response.status_code == 201

    response = client.get(
        "/api/events/",
        params={"search": "Python Conference"}
    )

    assert response.status_code == 200

    data = response.json()

    assert any(
        event["event_code"] == "EVT004"
        for event in data
    )


def test_search_events_by_venue():
    event_data = {
        "event_code": "EVT005",
        "name": "Java Conference",
        "venue": "Bangalore",
        "category": "Technology",
        "event_datetime": "2027-04-15T10:00:00",
        "ticket_price": 500,
        "available_seats": 100
    }

    create_response = client.post(
        "/api/events/",
        json=event_data
    )

    assert create_response.status_code == 201

    response = client.get(
        "/api/events/",
        params={"search": "Bangalore"}
    )

    assert response.status_code == 200

    data = response.json()

    assert any(
        event["event_code"] == "EVT005"
        for event in data
    )
