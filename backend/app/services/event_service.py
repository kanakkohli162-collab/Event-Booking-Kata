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


def search_events(db, name=None, venue=None, category=None,
                  date_from=None, date_to=None, min_price=None, max_price=None):
    query = db.query(Event).filter(Event.starts_at > datetime.now(timezone.utc).replace(tzinfo=None))
    if name:
        query = query.filter(Event.name.ilike(f"%{name}%"))
    if venue:
        query = query.filter(Event.venue.ilike(f"%{venue}%"))
    if category:
        query = query.filter(Event.category.ilike(f"%{category}%"))
    if date_from:
        query = query.filter(Event.starts_at >= date_from)
    if date_to:
        query = query.filter(Event.starts_at <= date_to)
    if min_price is not None:
        query = query.filter(Event.price_paise >= min_price)
    if max_price is not None:
        query = query.filter(Event.price_paise <= max_price)
    return query.order_by(Event.starts_at).all()