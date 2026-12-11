from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.api import router
from app.database import init_db
from app.services.errors import (
    ConflictError,
    DuplicateEmailError,
    ForbiddenError,
    InvalidCredentialsError,
    InvalidInputError,
    NotFoundError,
)

init_db()

app = FastAPI(title="Event Ticket Booking")
app.include_router(router)

# Each business error becomes an HTTP status code.
ERROR_STATUS = {
    InvalidInputError: 400,
    InvalidCredentialsError: 401,
    ForbiddenError: 403,
    NotFoundError: 404,
    ConflictError: 409,
    DuplicateEmailError: 409,
}


def _make_handler(status):
    async def handler(request, exc):
        return JSONResponse(status_code=status, content={"detail": str(exc) or exc.__doc__})
    return handler


for exc_type, status in ERROR_STATUS.items():
    app.add_exception_handler(exc_type, _make_handler(status))