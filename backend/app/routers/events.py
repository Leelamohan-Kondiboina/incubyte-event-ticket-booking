
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.event import Event
from app.schemas.event import EventCreate, EventUpdate, EventResponse
from app.routers.auth import get_current_admin

router = APIRouter(
    prefix="/api/events",
    tags=["Events"]
)


@router.post("/", response_model=EventResponse, status_code=201)
def create_event(
    event_data: EventCreate,
    db: Session = Depends(get_db),
    admin=Depends(get_current_admin)
):
    existing_event = db.query(Event).filter(
        Event.event_code == event_data.event_code
    ).first()

    if existing_event:
        raise HTTPException(
            status_code=400,
            detail="Event code already exists"
        )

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


@router.get("/", response_model=list[EventResponse])
def list_upcoming_events(
    category: str | None = Query(default=None),
    search: str | None = Query(default=None),
    db: Session = Depends(get_db)
):
    current_datetime = datetime.now()

    query = db.query(Event).filter(
        Event.event_datetime >= current_datetime
    )

    if category:
        query = query.filter(
            Event.category.ilike(f"%{category}%")
        )

    if search:
        search_term = f"%{search}%"

        query = query.filter(
            (Event.name.ilike(search_term))
            | (Event.venue.ilike(search_term))
            | (Event.category.ilike(search_term))
        )

    return query.order_by(
        Event.event_datetime.asc()
    ).all()


@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    event_data: EventUpdate,
    db: Session = Depends(get_db),
    admin=Depends(get_current_admin)
):
    event = db.query(Event).filter(
        Event.id == event_id
    ).first()

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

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

    event.name = event_data.name
    event.venue = event_data.venue
    event.category = event_data.category
    event.event_datetime = event_data.event_datetime
    event.ticket_price = event_data.ticket_price
    event.available_seats = event_data.available_seats

    db.commit()
    db.refresh(event)

    return event


@router.delete("/{event_id}")
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    admin=Depends(get_current_admin)
):
    event = db.query(Event).filter(
        Event.id == event_id
    ).first()

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    db.delete(event)
    db.commit()

    return {
        "message": "Event deleted successfully"
    }
