from datetime import datetime, timedelta, timezone

import pytest

from app.models import Event
from app.services.booking_service import book_tickets
from app.services.errors import ConflictError, ForbiddenError
from app.services.event_service import create_event, delete_event


def _make(db, code):
    return create_event(
        db,
        role="admin",
        code=code,
        name="Show",
        venue="Hall A",
        category="Music",
        starts_at=datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(days=2),
        price_paise=50000,
        seats_available=10,
    )


def test_admin_deletes_event_without_bookings(db_session):
    event = _make(db_session, "D-1")
    delete_event(db_session, role="admin", event_id=event.id)
    assert db_session.query(Event).filter(Event.id == event.id).first() is None


def test_cannot_delete_event_with_bookings(db_session):
    event = _make(db_session, "D-2")
    book_tickets(db_session, user_id=1, event_id=event.id, tickets=1)
    with pytest.raises(ConflictError):
        delete_event(db_session, role="admin", event_id=event.id)
    assert db_session.query(Event).filter(Event.id == event.id).first() is not None


def test_user_cannot_delete_event(db_session):
    event = _make(db_session, "D-3")
    with pytest.raises(ForbiddenError):
        delete_event(db_session, role="user", event_id=event.id)