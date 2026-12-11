
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import update

from app.database import get_db
from app.models.booking import Booking
from app.models.event import Event
from app.routers.auth import get_current_user
from app.schemas.booking import BookingCreate, BookingResponse


router = APIRouter(
    prefix="/api/bookings",
    tags=["Bookings"]
)


@router.post(
    "/",
    response_model=BookingResponse,
    status_code=201
)
def book_tickets(
    booking_data: BookingCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    event = db.query(Event).filter(
        Event.id == booking_data.event_id
    ).first()

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    event_datetime = event.event_datetime

    if event_datetime.tzinfo is not None:
        current_datetime = datetime.now(event_datetime.tzinfo)
    else:
        current_datetime = datetime.now()

    if event_datetime <= current_datetime:
        raise HTTPException(
            status_code=400,
            detail="Cannot book tickets for past events"
        )

    result = db.execute(
        update(Event)
        .where(
            Event.id == booking_data.event_id,
            Event.available_seats >= booking_data.ticket_count
        )
        .values(
            available_seats=(
                Event.available_seats - booking_data.ticket_count
            )
        )
    )

    if result.rowcount == 0:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Not enough seats available"
        )

    total_price = (
        event.ticket_price * booking_data.ticket_count
    )

    new_booking = Booking(
        user_id=current_user.id,
        event_id=event.id,
        ticket_count=booking_data.ticket_count,
        total_price=total_price,
        booking_datetime=datetime.now(),
        status="booked"
    )

    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)

    return new_booking


@router.get(
    "/me",
    response_model=list[BookingResponse]
)
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    bookings = db.query(Booking).filter(
        Booking.user_id == current_user.id
    ).order_by(
        Booking.booking_datetime.desc()
    ).all()

    return bookings


@router.delete("/{booking_id}")
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    if booking.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You can only cancel your own bookings"
        )

    if booking.status != "booked":
        raise HTTPException(
            status_code=400,
            detail="Booking is already cancelled"
        )

    event = db.query(Event).filter(
        Event.id == booking.event_id
    ).first()

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    event_datetime = event.event_datetime

    if event_datetime.tzinfo is not None:
        current_datetime = datetime.now(event_datetime.tzinfo)
    else:
        current_datetime = datetime.now()

    if event_datetime <= current_datetime:
        raise HTTPException(
            status_code=400,
            detail="Cannot cancel booking after the event has started"
        )

    event.available_seats += booking.ticket_count
    booking.status = "cancelled"

    db.commit()
    db.refresh(booking)

    return {
        "message": "Booking cancelled successfully",
        "status": booking.status
    }
