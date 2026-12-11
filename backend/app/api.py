from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer
from pydantic import BaseModel, Field

from app.database import SessionLocal
from app.security import decode_token
from app.services.auth_service import login_user, register_user
from app.services.booking_service import book_tickets, cancel_booking, list_my_bookings
from app.services.event_service import (
    add_seats,
    create_event,
    delete_event,
    list_upcoming_events,
    search_events,
    update_event,
)

router = APIRouter()
bearer = HTTPBearer(auto_error=False)


class RegisterIn(BaseModel):
    name: str = Field(min_length=1)
    email: str
    password: str = Field(min_length=6)


class LoginIn(BaseModel):
    email: str
    password: str


class EventIn(BaseModel):
    event_code: str = Field(min_length=1)
    name: str
    venue: str
    category: str
    starts_at: datetime
    price_paise: int = Field(ge=0)
    seats_available: int = Field(ge=0)


class EventUpdateIn(BaseModel):
    event_code: Optional[str] = None
    name: Optional[str] = None
    venue: Optional[str] = None
    category: Optional[str] = None
    starts_at: Optional[datetime] = None
    price_paise: Optional[int] = Field(default=None, ge=0)


class SeatsIn(BaseModel):
    count: int


class BookIn(BaseModel):
    tickets: int


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_me(credentials=Depends(bearer)):
    if credentials is None:
        raise HTTPException(status_code=401, detail="Login required")
    try:
        payload = decode_token(credentials.credentials)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return {"id": int(payload["sub"]), "role": payload.get("role", "user")}


def to_utc_naive(value):
    if value is None:
        return None
    if value.tzinfo is not None:
        value = value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


def event_out(e):
    return {
        "id": e.id,
        "event_code": e.event_code,
        "name": e.name,
        "venue": e.venue,
        "category": e.category,
        "starts_at": e.starts_at.isoformat(),
        "price_paise": e.price_paise,
        "seats_available": e.seats_available,
    }


def booking_out(b):
    return {
        "id": b.id,
        "event_id": b.event_id,
        "tickets": b.tickets,
        "total_paise": b.total_paise,
        "status": b.status,
        "booked_at": b.booked_at.isoformat(),
    }


@router.post("/api/auth/register", status_code=201)
def register(body: RegisterIn, db=Depends(get_db)):
    user = register_user(db, body.name, body.email, body.password)
    return {"id": user.id, "name": user.name, "email": user.email}


@router.post("/api/auth/login")
def login(body: LoginIn, db=Depends(get_db)):
    token = login_user(db, body.email, body.password)
    return {"access_token": token, "token_type": "bearer"}


@router.get("/api/events/upcoming")
def upcoming(me=Depends(get_me), db=Depends(get_db)):
    return [event_out(e) for e in list_upcoming_events(db)]


@router.get("/api/events/search")
def search(
    name: Optional[str] = None,
    venue: Optional[str] = None,
    category: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    min_price: Optional[int] = None,
    max_price: Optional[int] = None,
    me=Depends(get_me),
    db=Depends(get_db),
):
    events = search_events(
        db,
        name=name,
        venue=venue,
        category=category,
        date_from=to_utc_naive(date_from),
        date_to=to_utc_naive(date_to),
        min_price=min_price,
        max_price=max_price,
    )
    return [event_out(e) for e in events]


@router.post("/api/events", status_code=201)
def create(body: EventIn, me=Depends(get_me), db=Depends(get_db)):
    event = create_event(
        db,
        me["role"],
        body.event_code,
        body.name,
        body.venue,
        body.category,
        to_utc_naive(body.starts_at),
        body.price_paise,
        body.seats_available,
    )
    return event_out(event)


@router.put("/api/events/{event_id}")
def update(event_id: int, body: EventUpdateIn, me=Depends(get_me), db=Depends(get_db)):
    event = update_event(
        db,
        me["role"],
        event_id,
        code=body.event_code,
        name=body.name,
        venue=body.venue,
        category=body.category,
        starts_at=to_utc_naive(body.starts_at),
        price_paise=body.price_paise,
    )
    return event_out(event)


@router.delete("/api/events/{event_id}", status_code=204)
def delete(event_id: int, me=Depends(get_me), db=Depends(get_db)):
    delete_event(db, me["role"], event_id)
    return None


@router.post("/api/events/{event_id}/seats")
def seats(event_id: int, body: SeatsIn, me=Depends(get_me), db=Depends(get_db)):
    event = add_seats(db, me["role"], event_id, body.count)
    return event_out(event)


@router.post("/api/events/{event_id}/bookings", status_code=201)
def book(event_id: int, body: BookIn, me=Depends(get_me), db=Depends(get_db)):
    booking = book_tickets(db, me["id"], event_id, body.tickets)
    return booking_out(booking)


@router.get("/api/bookings/me")
def my_bookings(me=Depends(get_me), db=Depends(get_db)):
    return [booking_out(b) for b in list_my_bookings(db, me["id"])]


@router.post("/api/bookings/{booking_id}/cancel")
def cancel(booking_id: int, me=Depends(get_me), db=Depends(get_db)):
    booking = cancel_booking(db, me["id"], booking_id)
    return booking_out(booking)