
from fastapi import FastAPI

from app.database import Base, engine
from app.models.user import User
from app.models.event import Event
from app.routers.auth import router as auth_router
from app.routers.events import router as events_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="TDD Kata: Event Ticket Booking System"
)

app.include_router(auth_router)
app.include_router(events_router)


@app.get("/")
def homepage():
    return {
        "message": "Event Ticket Booking System API"
    }
