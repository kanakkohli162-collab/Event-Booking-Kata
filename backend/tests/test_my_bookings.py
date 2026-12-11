from datetime import datetime, timedelta, timezone

import pytest

from app.services.booking_service import book_tickets, cancel_booking, list_my_bookings
from app.services.errors import ConflictError, ForbiddenError
from app.services.event_service import create_event


def _make(db, code, days=2, seats=10):
    return create_event(
        db,
        role="admin",
        code=code,
        name="Show",
        venue="Hall A",
        category="Music",
        starts_at=datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(days=days),
        price_paise=50000,
        seats_available=seats,
    )


def test_my_bookings_shows_only_own(db_session):
    event = _make(db_session, "M-1")
    mine = book_tickets(db_session, user_id=1, event_id=event.id, tickets=1)
    book_tickets(db_session, user_id=2, event_id=event.id, tickets=1)
    ids = [b.id for b in list_my_bookings(db_session, user_id=1)]
    assert ids == [mine.id]


def test_only_owner_can_cancel(db_session):
    event = _make(db_session, "M-2")
    booking = book_tickets(db_session, user_id=1, event_id=event.id, tickets=1)
    with pytest.raises(ForbiddenError):
        cancel_booking(db_session, user_id=2, booking_id=booking.id)


def test_cancel_returns_seats(db_session):
    event = _make(db_session, "M-3", seats=10)
    booking = book_tickets(db_session, user_id=1, event_id=event.id, tickets=3)
    cancelled = cancel_booking(db_session, user_id=1, booking_id=booking.id)
    assert cancelled.status == "cancelled"
    assert event.seats_available == 10


def test_cannot_cancel_twice(db_session):
    event = _make(db_session, "M-4")
    booking = book_tickets(db_session, user_id=1, event_id=event.id, tickets=1)
    cancel_booking(db_session, user_id=1, booking_id=booking.id)
    with pytest.raises(ConflictError):
        cancel_booking(db_session, user_id=1, booking_id=booking.id)


def test_cannot_cancel_after_event_started(db_session):
    event = _make(db_session, "M-5")
    booking = book_tickets(db_session, user_id=1, event_id=event.id, tickets=1)
    event.starts_at = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(hours=1)
    db_session.commit()
    with pytest.raises(ConflictError):
        cancel_booking(db_session, user_id=1, booking_id=booking.id)