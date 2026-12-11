
from fastapi import FastAPI

app = FastAPI(
    title="TDD Kata: Event Ticket Booking System"
)


@app.get("/")
def homepage():
    return {
        "message": "Event Ticket Booking System API"
    }
