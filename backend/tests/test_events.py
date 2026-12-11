from datetime import datetime, timedelta, timezone
import pytest
from app.services.event_service import create_event
from app.services.errors import ForbiddenError


def future_time():
    return datetime.now(timezone.utc) + timedelta(days=7)


def test_normal_user_cannot_create_event(db_session):
    with pytest.raises(ForbiddenError):
        create_event(db_session, role="user", code="CON-101", name="Rock Night",
                     venue="Hall A", category="concert", starts_at=future_time(),
                     price_paise=49900, seats_available=100)


def test_admin_creates_event_with_seats(db_session):
    event = create_event(db_session, role="admin", code="CON-101", name="Rock Night",
                         venue="Hall A", category="concert", starts_at=future_time(),
                         price_paise=49900, seats_available=100)
    assert event.event_code == "CON-101"
    assert event.seats_available == 100