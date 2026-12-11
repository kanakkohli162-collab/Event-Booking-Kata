from datetime import datetime, timezone

from app.models import Booking, Event
from app.services.errors import ConflictError, ForbiddenError, InvalidInputError, NotFoundError


def _now_utc():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def book_tickets(db, user_id, event_id, tickets):
    if not isinstance(tickets, int) or tickets < 1:
        raise InvalidInputError("Tickets must be a whole number, 1 or more")
    now_utc = _now_utc()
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


def list_my_bookings(db, user_id):
    return db.query(Booking).filter(Booking.user_id == user_id).order_by(Booking.booked_at).all()


def cancel_booking(db, user_id, booking_id):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if booking is None:
        raise NotFoundError("Booking not found")
    if booking.user_id != user_id:
        raise ForbiddenError("You can only cancel your own bookings")
    if booking.status == "cancelled":
        raise ConflictError("Booking is already cancelled")
    event = db.query(Event).filter(Event.id == booking.event_id).first()
    if event.starts_at <= _now_utc():
        raise ConflictError("Event has already started")
    booking.status = "cancelled"
    event.seats_available += booking.tickets
    db.commit()
    return booking