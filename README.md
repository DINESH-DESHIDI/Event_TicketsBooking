# EventPass — Event Ticket Booking System

A full-stack **Event Ticket Booking System** built with **FastAPI**, **MongoDB (Motor)**, **React**, and **Tailwind CSS**, following **Test-Driven Development (Red-Green-Refactor)**, **SOLID principles**, and a clean **Layered Architecture**.

---

## Project Overview

EventPass lets users browse upcoming events, search and filter by name, venue, category, date range, or price range, book tickets with real-time seat availability checks, and cancel eligible bookings before an event starts. Admin users can create, update, and delete events as well as add seats to existing events.

### Architecture (Clean Layered Design)

- **Domain Layer (`backend/app/domain/`)**: Core entities (`User`, `Event`, `Booking`), business invariants, custom domain exceptions, and abstract repository interfaces (`UserRepository`, `EventRepository`, `BookingRepository`) following Dependency Inversion.
- **Service Layer (`backend/app/services/`)**: Application use cases (`AuthService`, `EventService`, `BookingService`) enforcing unique `event_code`, atomic seat deduction, past-event guards, and cancellation rules.
- **Infrastructure Layer (`backend/app/infrastructure/`)**: Motor/PyMongo MongoDB repository implementations, database indexes (`email` and `event_code` unique indexes), bcrypt password hashing, and JWT token utilities.
- **Presentation Layer (`backend/app/presentation/` & `frontend/src/`)**: FastAPI routers, Pydantic schemas, role-based dependencies (`get_current_user`, `require_admin`), and the React + Tailwind SPA.

---

## Tech Stack

- **Backend**: Python 3.12 (tested on 3.12.10, compatible with 3.12.11), FastAPI, Motor (async MongoDB driver), PyMongo, PyJWT, bcrypt, Pydantic v2
- **Database**: MongoDB
- **Frontend**: React 18, Vite, Tailwind CSS, HTML5, CSS3
- **Testing**: Pytest, pytest-asyncio, httpx, mongomock-motor (backend); Vitest, React Testing Library, jsdom (frontend)

---

## Local Setup & Run Instructions

### Prerequisites

- Python 3.11+
- Node.js 18+ and npm
- MongoDB running locally on `mongodb://localhost:27017` (or a MongoDB Atlas connection string)

### 1. Backend Setup

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

Start the FastAPI server:

```bash
uvicorn app.main:app --reload --port 8000
```

API documentation will be available at `http://localhost:8000/docs`.

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser. Vite proxies `/api/*` requests to `http://127.0.0.1:8000`.

---

## Running Tests & Test Report Summary

### Backend Tests

```bash
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

### Frontend Tests

```bash
cd frontend
npm test
```

### Test Report Summary

| Suite | Scope | Result |
| --- | --- | --- |
| Backend (`pytest`) | Auth & JWT role protection, unique `event_code` on create/update, event search & filtering, valid/invalid ticket counts, past-event booking guard, admin seat addition, booking cancellation & seat restoration | **16 passed** |
| Frontend (`vitest`) | Auth login/register toggle, disabled booking controls for sold-out/started events, booking action, eligible cancellation button visibility | **3 passed** |

---

## Screenshots

> Add screenshots of your running application here before final submission:

1. **Login & Registration View** — `![Auth View](docs/screenshots/auth.png)`
2. **Upcoming Events Dashboard & Filters** — `![Events Dashboard](docs/screenshots/events.png)`
3. **My Bookings & Cancellation** — `![My Bookings](docs/screenshots/bookings.png)`
4. **Admin Event & Seat Management** — `![Admin Panel](docs/screenshots/admin.png)`

---

## My AI Usage

### Tools Used
- **Antigravity / Gemini** for architecture planning, TDD test case design, FastAPI + MongoDB boilerplate generation, and React + Tailwind UI scaffolding.

### How I Used Them
1. **Architecture & Planning**: Used AI to structure the backend into Domain, Service, Infrastructure, and Presentation layers with abstract repository interfaces so business logic stays decoupled from MongoDB.
2. **TDD Workflow (Red-Green-Refactor)**: Wrote failing tests first for each feature slice (auth, events, bookings) and used AI to help draft edge-case scenarios (e.g., updating an event while keeping its own `event_code` vs. colliding with another event's code, or cancelling a booking after an event starts).
3. **Concurrency & Edge Cases**: Reviewed AI-suggested MongoDB queries and ensured seat decrements and booking cancellations use atomic conditional updates (`find_one_and_update`) rather than read-modify-write race conditions.
4. **Frontend UI & Tests**: Used AI to scaffold responsive Tailwind components and Vitest + React Testing Library tests, then verified all API contracts against the backend schemas.

### Reflection & Interview Talking Points
- **What worked well**: Using AI to accelerate boilerplate (Pydantic schemas, router wiring, Tailwind layouts) freed up time to focus on domain invariants, clean error mapping, and edge-case testing.
- **What I verified manually**: Checked that `datetime` timezone normalization (`ensure_utc`) works consistently across Motor and `mongomock-motor`, verified URL query parameter encoding for ISO timestamps in search tests, and confirmed that `/api/events/search` is registered before `/api/events/{event_id}` in FastAPI.
- **Key takeaway**: AI is most effective when paired with strict TDD—failing tests immediately catch subtle mismatches in status codes, route ordering, or validation rules.
