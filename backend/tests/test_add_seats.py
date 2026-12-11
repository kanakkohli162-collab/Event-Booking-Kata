from datetime import datetime, timedelta, timezone

import pytest

from app.services.errors import ForbiddenError, InvalidInputError
from app.services.event_service import add_seats, create_event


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


def test_admin_adds_seats(db_session):
    event = _make(db_session, "A-1")
    updated = add_seats(db_session, role="admin", event_id=event.id, count=5)
    assert updated.seats_available == 15


def test_user_cannot_add_seats(db_session):
    event = _make(db_session, "A-2")
    with pytest.raises(ForbiddenError):
        add_seats(db_session, role="user", event_id=event.id, count=5)


def test_add_seats_must_be_at_least_one(db_session):
    event = _make(db_session, "A-3")
    with pytest.raises(InvalidInputError):
        add_seats(db_session, role="admin", event_id=event.id, count=0)