from datetime import datetime, timezone

from app.models import Booking, Event
from app.services.errors import ConflictError, InvalidInputError, NotFoundError


def book_tickets(db, user_id, event_id, tickets):
    if not isinstance(tickets, int) or tickets < 1:
        raise InvalidInputError("Tickets must be a whole number, 1 or more")
    now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
    event = db.query(Event).filter(Event.id == event_id).first()
    if event is None:
        raise NotFoundError("Event not found")
    if event.starts_at <= now_utc:
        raise ConflictError("Event has already started")
    if tickets > event.seats_available:
        raise ConflictError("Not enough seats left")
    event.seats_available -= tickets
    booking = Booking(
        user_id=user_id,
        event_id=event_id,
        tickets=tickets,
        total_paise=event.price_paise * tickets,
        status="confirmed",
        booked_at=now_utc,
    )
    db.add(booking)
    db.commit()
    return booking