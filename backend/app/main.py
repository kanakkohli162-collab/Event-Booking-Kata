from fastapi import Depends, FastAPI
from app.dependencies import get_current_user_id

app = FastAPI(title="Event Ticket Booking")


@app.get("/api/bookings/me")
def my_bookings(user_id: int = Depends(get_current_user_id)):
    # The real booking list comes in a later step. For now, return an empty list.
    return {"user_id": user_id, "bookings": []}