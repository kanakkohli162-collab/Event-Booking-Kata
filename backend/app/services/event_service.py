from datetime import datetime, timezone

from app.models import Event
from app.services.errors import ForbiddenError


def create_event(db, role, code, name, venue, category, starts_at, price_paise, seats_available):
    if role != "admin":
        raise ForbiddenError("Only admins can add events")
    event = Event(
        event_code=code.strip().upper(),
        name=name,
        venue=venue,
        category=category,
        starts_at=starts_at,
        price_paise=price_paise,
        seats_available=seats_available,
    )
    db.add(event)
    db.commit()
    return event


def list_upcoming_events(db):
    now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
    return db.query(Event).filter(Event.starts_at > now_utc).order_by(Event.starts_at).all()