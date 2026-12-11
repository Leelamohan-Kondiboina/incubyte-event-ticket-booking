
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.event import Event
from app.schemas.event import EventCreate, EventResponse

router = APIRouter(
    prefix="/api/events",
    tags=["Events"]
)


@router.post("/", response_model=EventResponse, status_code=201)
def create_event(
    event_data: EventCreate,
    db: Session = Depends(get_db)
):
    # Check whether the event code already exists
    existing_event = db.query(Event).filter(
        Event.event_code == event_data.event_code
    ).first()

    if existing_event:
        raise HTTPException(
            status_code=400,
            detail="Event code already exists"
        )

    # Check whether the event date is in the future
    event_datetime = event_data.event_datetime

    if event_datetime.tzinfo is not None:
        current_datetime = datetime.now(event_datetime.tzinfo)
    else:
        current_datetime = datetime.now()

    if event_datetime <= current_datetime:
        raise HTTPException(
            status_code=400,
            detail="Event date must be in the future"
        )

    # Create a new event
    new_event = Event(
        event_code=event_data.event_code,
        name=event_data.name,
        venue=event_data.venue,
        category=event_data.category,
        event_datetime=event_data.event_datetime,
        ticket_price=event_data.ticket_price,
        available_seats=event_data.available_seats
    )

    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    return new_event
