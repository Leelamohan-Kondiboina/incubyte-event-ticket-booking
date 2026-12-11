
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class EventCreate(BaseModel):
    event_code: str
    name: str
    venue: str
    category: str
    event_datetime: datetime
    ticket_price: float = Field(gt=0)
    available_seats: int = Field(ge=0)


class EventUpdate(BaseModel):
    name: str
    venue: str
    category: str
    event_datetime: datetime
    ticket_price: float = Field(gt=0)
    available_seats: int = Field(ge=0)


class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_code: str
    name: str
    venue: str
    category: str
    event_datetime: datetime
    ticket_price: float
    available_seats: int
