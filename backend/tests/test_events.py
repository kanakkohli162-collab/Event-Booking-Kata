from datetime import datetime, timedelta, timezone

import pytest

from app.services.errors import ForbiddenError
from app.services.event_service import create_event, list_upcoming_events


def test_normal_user_cannot_create_event(db_session):
    with pytest.raises(ForbiddenError):
        create_event(
            db_session,
            role="user",
            code="CON-101",
            name="Concert",
            venue="Hall",
            category="Music",
            starts_at=datetime(2030, 1, 1, 18, 0),
            price_paise=50000,
            seats_available=100,
        )


def test_admin_creates_event_with_seats(db_session):
    event = create_event(
        db_session,
        role="admin",
        code="con-101",
        name="Concert",
        venue="Hall",
        category="Music",
        starts_at=datetime(2030, 1, 1, 18, 0),
        price_paise=50000,
        seats_available=100,
    )
    assert event.event_code == "CON-101"
    assert event.seats_available == 100


def test_upcoming_list_hides_past_events(db_session):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    create_event(
        db_session,
        role="admin",
        code="PAST-1",
        name="Old show",
        venue="Hall",
        category="Music",
        starts_at=now - timedelta(days=1),
        price_paise=50000,
        seats_available=10,
    )
    create_event(
        db_session,
        role="admin",
        code="NEXT-1",
        name="New show",
        venue="Hall",
        category="Music",
        starts_at=now + timedelta(days=1),
        price_paise=50000,
        seats_available=10,
    )
    codes = [event.event_code for event in list_upcoming_events(db_session)]
    assert "PAST-1" not in codes
    assert "NEXT-1" in codes