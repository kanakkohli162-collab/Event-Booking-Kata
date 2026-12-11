from datetime import datetime, timezone

from app.models import Booking, Event
from app.services.errors import ConflictError, ForbiddenError, InvalidInputError, NotFoundError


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


def update_event(db, role, event_id, code=None, name=None, venue=None,
                 category=None, starts_at=None, price_paise=None):
    if role != "admin":
        raise ForbiddenError("Only admins can change events")
    event = db.query(Event).filter(Event.id == event_id).first()
    if event is None:
        raise NotFoundError("Event not found")
    if code is not None:
        new_code = code.strip().upper()
        clash = db.query(Event).filter(Event.event_code == new_code, Event.id != event_id).first()
        if clash:
            raise ConflictError("Event code already exists")
        event.event_code = new_code
    if name is not None:
        event.name = name
    if venue is not None:
        event.venue = venue
    if category is not None:
        event.category = category
    if starts_at is not None:
        event.starts_at = starts_at
    if price_paise is not None:
        event.price_paise = price_paise
    db.commit()
    return event


def add_seats(db, role, event_id, count):
    if role != "admin":
        raise ForbiddenError("Only admins can add seats")
    if not isinstance(count, int) or count < 1:
        raise InvalidInputError("Seats to add must be a whole number, 1 or more")
    event = db.query(Event).filter(Event.id == event_id).first()
    if event is None:
        raise NotFoundError("Event not found")
    event.seats_available += count
    db.commit()
    return event


def delete_event(db, role, event_id):
    if role != "admin":
        raise ForbiddenError("Only admins can delete events")
    event = db.query(Event).filter(Event.id == event_id).first()
    if event is None:
        raise NotFoundError("Event not found")
    if db.query(Booking).filter(Booking.event_id == event_id).first() is not None:
        raise ConflictError("Event has bookings and cannot be deleted")
    db.delete(event)
    db.commit()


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