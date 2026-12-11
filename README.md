# Event Ticket Booking

A small event ticket booking system. Users can register, log in, search upcoming events, book tickets, see their bookings and cancel them. Admins can create, update and delete events and add seats.

## Tech stack

- **Backend:** Python, FastAPI, SQLAlchemy, SQLite, PyJWT (tokens), bcrypt (password hashing), pytest
- **Frontend:** React, Vite, Tailwind CSS

## Project layout

```
backend/
  app/
    api.py              web addresses (endpoints)
    main.py             app start and error codes
    models.py           database tables
    security.py         passwords and tokens
    services/           business rules (events, bookings, auth)
  tests/                automated tests
  make_admin.py         makes a user an admin
frontend/
  src/App.jsx           all screens (login, events, bookings, admin)
```

## Setup

### 1. Backend

```
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

The API runs at http://127.0.0.1:8000.

### 2. Frontend

Open a second terminal:

```
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 in the browser. The frontend sends `/api` requests to the backend through a proxy (set in `vite.config.js`).

### 3. Make an admin

1. Register an account in the app.
2. Run this from the `backend` folder: `python make_admin.py your@email.com`
3. Log out and log in again. The Admin tab appears.

## Running the tests

```
cd backend
python -m pytest
```

## Test report

Last run: **29 passed** (2 warnings: a JWT key length warning and an httpx deprecation notice from FastAPI's test client).

Tests cover: registration and password hashing, login and tokens, protected routes, admin-only event creation, upcoming and search lists, update and delete rules, adding seats, booking rules (seat count, past events, zero tickets), my bookings, and cancel rules (owner only, once only, before the event starts, seats returned).

## Development approach (TDD)

Each feature was built test first. The Git history shows the steps: a `test:` commit with failing tests (red), then a `feat:` commit with the code that makes them pass (green).

## Screenshots

Screenshots are in `docs/screenshots/`: login, events search and booking, my bookings with cancel, admin page.

## Known limits

- The JWT secret has a development default. Set the `JWT_SECRET` environment variable (32+ characters) before real use.
- Times are stored in UTC.
- Booking seat updates are not yet protected against two people booking the last seat at the same moment.

## My AI usage

I used Claude (an AI assistant made by Anthropic) for this project. Claude helped me:

- choose the stack and plan the folder structure and business rules,
- explain each step in simple words, and write the first version of each file,
- explain errors from pytest and PowerShell, and suggest fixes.

I ran every command, read every test result, fixed the errors myself, and made each Git commit. Where Claude's code was wrong (for example, wrong file contents or an import loop), pytest showed it and we fixed it together. The unedited chat exports are in the `prompts/` folder.