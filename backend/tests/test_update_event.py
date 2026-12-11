from datetime import datetime, timedelta, timezone

import pytest

from app.services.errors import ConflictError, NotFoundError
from app.services.event_service import create_event, update_event


def _make(db, code, days=2, price=50000):
    return create_event(
        db,
        role="admin",
        code=code,
        name="Show",
        venue="Hall A",
        category="Music",
        starts_at=datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(days=days),
        price_paise=price,
        seats_available=10,
    )


def test_admin_updates_name_and_price_but_not_seats(db_session):
    event = _make(db_session, "U-1")
    updated = update_event(db_session, role="admin", event_id=event.id, name="New Name", price_paise=75000)
    assert updated.name == "New Name"
    assert updated.price_paise == 75000
    assert updated.seats_available == 10


def test_update_refuses_duplicate_code(db_session):
    _make(db_session, "U-2")
    other = _make(db_session, "U-3")
    with pytest.raises(ConflictError):
        update_event(db_session, role="admin", event_id=other.id, code="U-2")


def test_update_missing_event_is_not_found(db_session):
    with pytest.raises(NotFoundError):
        update_event(db_session, role="admin", event_id=9999, name="X")