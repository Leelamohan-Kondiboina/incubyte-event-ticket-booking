
from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database import SessionLocal
from app.models.user import User
from app.models.event import Event
from app.models.booking import Booking
from app.routers.auth import pwd_context


client = TestClient(app)


@pytest.fixture
def customer_token():
    db = SessionLocal()

    existing_customer = db.query(User).filter(
        User.email == "bookingcustomer@example.com"
    ).first()

    if existing_customer:
        db.query(Booking).filter(
            Booking.user_id == existing_customer.id
        ).delete(synchronize_session=False)

    db.query(Booking).filter(
        Booking.event_id.in_(
            db.query(Event.id).filter(
                Event.event_code.in_(["BOOK001", "BOOK002"])
            )
        )
    ).delete(synchronize_session=False)

    db.query(Event).filter(
        Event.event_code.in_(["BOOK001", "BOOK002"])
    ).delete(synchronize_session=False)

    db.query(User).filter(
        User.email == "bookingcustomer@example.com"
    ).delete(synchronize_session=False)

    customer = User(
        name="Booking Customer",
        email="bookingcustomer@example.com",
        password=pwd_context.hash("Customer@123"),
        role="customer"
    )

    db.add(customer)
    db.commit()
    db.close()

    response = client.post(
        "/api/auth/login",
        data={
            "username": "bookingcustomer@example.com",
            "password": "Customer@123"
        }
    )

    assert response.status_code == 200

    yield response.json()["access_token"]

    db = SessionLocal()

    existing_customer = db.query(User).filter(
        User.email == "bookingcustomer@example.com"
    ).first()

    if existing_customer:
        db.query(Booking).filter(
            Booking.user_id == existing_customer.id
        ).delete(synchronize_session=False)

    db.query(Booking).filter(
        Booking.event_id.in_(
            db.query(Event.id).filter(
                Event.event_code.in_(["BOOK001", "BOOK002"])
            )
        )
    ).delete(synchronize_session=False)

    db.query(Event).filter(
        Event.event_code.in_(["BOOK001", "BOOK002"])
    ).delete(synchronize_session=False)

    db.query(User).filter(
        User.email == "bookingcustomer@example.com"
    ).delete(synchronize_session=False)

    db.commit()
    db.close()


@pytest.fixture
def sample_event():
    db = SessionLocal()

    event = Event(
        event_code="BOOK001",
        name="Python Developer Conference",
        venue="Bangalore",
        category="Technology",
        event_datetime=datetime.now() + timedelta(days=30),
        ticket_price=500,
        available_seats=100
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    event_id = event.id

    db.close()

    return event_id


def test_customer_can_book_tickets(customer_token, sample_event):
    response = client.post(
        "/api/bookings/",
        headers={
            "Authorization": f"Bearer {customer_token}"
        },
        json={
            "event_id": sample_event,
            "ticket_count": 2
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["event_id"] == sample_event
    assert data["ticket_count"] == 2
    assert data["total_price"] == 1000
    assert data["status"] == "booked"


def test_booking_more_than_available_seats(
    customer_token,
    sample_event
):
    response = client.post(
        "/api/bookings/",
        headers={
            "Authorization": f"Bearer {customer_token}"
        },
        json={
            "event_id": sample_event,
            "ticket_count": 101
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Not enough seats available"


def test_available_seats_decrease_after_booking(
    customer_token,
    sample_event
):
    response = client.post(
        "/api/bookings/",
        headers={
            "Authorization": f"Bearer {customer_token}"
        },
        json={
            "event_id": sample_event,
            "ticket_count": 2
        }
    )

    assert response.status_code == 201

    db = SessionLocal()

    event = db.query(Event).filter(
        Event.id == sample_event
    ).first()

    assert event.available_seats == 98

    db.close()


def test_booking_zero_tickets_is_rejected(
    customer_token,
    sample_event
):
    response = client.post(
        "/api/bookings/",
        headers={
            "Authorization": f"Bearer {customer_token}"
        },
        json={
            "event_id": sample_event,
            "ticket_count": 0
        }
    )

    assert response.status_code == 422


def test_booking_past_event_is_rejected(customer_token):
    db = SessionLocal()

    past_event = Event(
        event_code="BOOK002",
        name="Past Technology Conference",
        venue="Hyderabad",
        category="Technology",
        event_datetime=datetime.now() - timedelta(days=5),
        ticket_price=500,
        available_seats=50
    )

    db.add(past_event)
    db.commit()
    db.refresh(past_event)

    event_id = past_event.id
    db.close()

    response = client.post(
        "/api/bookings/",
        headers={
            "Authorization": f"Bearer {customer_token}"
        },
        json={
            "event_id": event_id,
            "ticket_count": 2
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Cannot book tickets for past events"


def test_booking_preserves_original_ticket_price(
    customer_token,
    sample_event
):
    booking_response = client.post(
        "/api/bookings/",
        headers={
            "Authorization": f"Bearer {customer_token}"
        },
        json={
            "event_id": sample_event,
            "ticket_count": 2
        }
    )

    assert booking_response.status_code == 201
    assert booking_response.json()["total_price"] == 1000

    db = SessionLocal()

    event = db.query(Event).filter(
        Event.id == sample_event
    ).first()

    event.ticket_price = 700
    db.commit()
    db.close()

    booking_data = booking_response.json()

    assert booking_data["total_price"] == 1000


def test_customer_can_view_own_bookings(
    customer_token,
    sample_event
):
    booking_response = client.post(
        "/api/bookings/",
        headers={
            "Authorization": f"Bearer {customer_token}"
        },
        json={
            "event_id": sample_event,
            "ticket_count": 2
        }
    )

    assert booking_response.status_code == 201

    response = client.get(
        "/api/bookings/me",
        headers={
            "Authorization": f"Bearer {customer_token}"
        }
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["event_id"] == sample_event
    assert response.json()[0]["ticket_count"] == 2

def test_customer_can_cancel_booking(
    customer_token,
    sample_event
):
    booking_response = client.post(
        "/api/bookings/",
        headers={
            "Authorization": f"Bearer {customer_token}"
        },
        json={
            "event_id": sample_event,
            "ticket_count": 2
        }
    )

    assert booking_response.status_code == 201
    booking_id = booking_response.json()["id"]

    response = client.delete(
        f"/api/bookings/{booking_id}",
        headers={
            "Authorization": f"Bearer {customer_token}"
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"


def test_cancellation_restores_available_seats(
    customer_token,
    sample_event
):
    client.post(
        "/api/bookings/",
        headers={
            "Authorization": f"Bearer {customer_token}"
        },
        json={
            "event_id": sample_event,
            "ticket_count": 3
        }
    )

    booking_response = client.get(
        "/api/bookings/me",
        headers={
            "Authorization": f"Bearer {customer_token}"
        }
    )

    booking_id = booking_response.json()[0]["id"]

    cancel_response = client.delete(
        f"/api/bookings/{booking_id}",
        headers={
            "Authorization": f"Bearer {customer_token}"
        }
    )

    assert cancel_response.status_code == 200

    db = SessionLocal()

    event = db.query(Event).filter(
        Event.id == sample_event
    ).first()

    assert event.available_seats == 100

    db.close()


def test_customer_cannot_cancel_booking_twice(
    customer_token,
    sample_event
):
    booking_response = client.post(
        "/api/bookings/",
        headers={
            "Authorization": f"Bearer {customer_token}"
        },
        json={
            "event_id": sample_event,
            "ticket_count": 2
        }
    )

    booking_id = booking_response.json()["id"]

    first_response = client.delete(
        f"/api/bookings/{booking_id}",
        headers={
            "Authorization": f"Bearer {customer_token}"
        }
    )

    second_response = client.delete(
        f"/api/bookings/{booking_id}",
        headers={
            "Authorization": f"Bearer {customer_token}"
        }
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 400


def test_customer_cannot_cancel_nonexistent_booking(
    customer_token
):
    response = client.delete(
        "/api/bookings/99999",
        headers={
            "Authorization": f"Bearer {customer_token}"
        }
    )

    assert response.status_code == 404

def test_customer_cannot_cancel_another_customers_booking(
    customer_token,
    sample_event
):
    # Customer A creates a booking
    booking_response = client.post(
        "/api/bookings/",
        headers={
            "Authorization": f"Bearer {customer_token}"
        },
        json={
            "event_id": sample_event,
            "ticket_count": 2
        }
    )

    assert booking_response.status_code == 201
    booking_id = booking_response.json()["id"]

    # Register Customer B
    register_response = client.post(
        "/api/auth/register",
        json={
            "name": "Another Customer",
            "email": "anothercustomer@example.com",
            "password": "Another@123"
        }
    )

    assert register_response.status_code == 201

    # Login as Customer B
    login_response = client.post(
        "/api/auth/login",
        data={
            "username": "anothercustomer@example.com",
            "password": "Another@123"
        }
    )

    assert login_response.status_code == 200

    another_token = login_response.json()["access_token"]

    # Customer B tries to cancel Customer A's booking
    response = client.delete(
        f"/api/bookings/{booking_id}",
        headers={
            "Authorization": f"Bearer {another_token}"
        }
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "You can only cancel your own bookings"

    # Cleanup Customer B
    db = SessionLocal()

    db.query(User).filter(
        User.email == "anothercustomer@example.com"
    ).delete(synchronize_session=False)

    db.commit()
    db.close()


def test_customer_cannot_cancel_booking_after_event_starts(
    customer_token,
    sample_event
):
    # Create a booking while the event is still upcoming
    booking_response = client.post(
        "/api/bookings/",
        headers={
            "Authorization": f"Bearer {customer_token}"
        },
        json={
            "event_id": sample_event,
            "ticket_count": 2
        }
    )

    assert booking_response.status_code == 201
    booking_id = booking_response.json()["id"]

    # Change the event date to the past
    db = SessionLocal()

    event = db.query(Event).filter(
        Event.id == sample_event
    ).first()

    event.event_datetime = datetime.now() - timedelta(days=1)

    db.commit()
    db.close()

    # Try cancelling after the event has started
    response = client.delete(
        f"/api/bookings/{booking_id}",
        headers={
            "Authorization": f"Bearer {customer_token}"
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Cannot cancel booking after the event has started"
