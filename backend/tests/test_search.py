from datetime import datetime, timedelta, timezone

from app.services.event_service import create_event, search_events


def _make(db, code, name, venue, category, days, price):
    return create_event(
        db,
        role="admin",
        code=code,
        name=name,
        venue=venue,
        category=category,
        starts_at=datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(days=days),
        price_paise=price,
        seats_available=10,
    )


def test_search_by_name_and_category(db_session):
    _make(db_session, "S-1", "Rock Night", "Hall A", "Music", 2, 50000)
    _make(db_session, "S-2", "Tech Talk", "Hall B", "Tech", 3, 20000)
    assert [e.name for e in search_events(db_session, name="rock")] == ["Rock Night"]
    assert [e.name for e in search_events(db_session, category="Tech")] == ["Tech Talk"]


def test_search_by_price_range(db_session):
    _make(db_session, "P-1", "Cheap", "Hall A", "Music", 2, 10000)
    _make(db_session, "P-2", "Costly", "Hall A", "Music", 2, 90000)
    names = [e.name for e in search_events(db_session, min_price=5000, max_price=50000)]
    assert names == ["Cheap"]