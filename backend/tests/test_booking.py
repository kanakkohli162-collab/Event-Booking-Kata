from datetime import datetime, timedelta, timezone

import pytest

from app.services.booking_service import book_tickets
from app.services.errors import ConflictError, InvalidInputError
from app.services.event_service import create_event


def _make(db, code, days=2, price=50000, seats=10):
    return create_event(
        db,
        role="admin",
        code=code,
        name="Show",
        venue="Hall A",
        category="Music",
        starts_at=datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(days=days),
        price_paise=price,
        seats_available=seats,
    )


def test_booking_reduces_seats_and_stores_total(db_session):
    event = _make(db_session, "B-1")
    booking = book_tickets(db_session, user_id=1, event_id=event.id, tickets=2)
    assert event.seats_available == 8
    assert booking.total_paise == 100000
    assert booking.status == "confirmed"


def test_cannot_book_more_than_seats_left(db_session):
    event = _make(db_session, "B-2", seats=10)
    with pytest.raises(ConflictError):
        book_tickets(db_session, user_id=1, event_id=event.id, tickets=11)
    assert event.seats_available == 10


def test_cannot_book_zero_tickets(db_session):
    event = _make(db_session, "B-3")
    with pytest.raises(InvalidInputError):
        book_tickets(db_session, user_id=1, event_id=event.id, tickets=0)


def test_cannot_book_past_event(db_session):
    event = _make(db_session, "B-4", days=-1)
    with pytest.raises(ConflictError):
        book_tickets(db_session, user_id=1, event_id=event.id, tickets=1)