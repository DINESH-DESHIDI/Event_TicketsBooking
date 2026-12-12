from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.domain.exceptions import (
    AuthenticationError,
    AuthorizationError,
    BookingAlreadyCancelledError,
    DomainError,
    DuplicateEmailError,
    DuplicateEventCodeError,
    EntityNotFoundError,
    InsufficientSeatsError,
    InvalidSeatAdditionError,
    InvalidTicketCountError,
    PastEventBookingError,
    UnauthorizedBookingActionError,
)
from app.infrastructure.database import close_mongo_client, ensure_indexes, get_db
from app.presentation.routers import auth, bookings, events


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await ensure_indexes(get_db())
    except Exception:
        # Allow app startup even if DB is injected/overridden in tests
        pass
    yield
    await close_mongo_client()


def _register_exception_handlers(app: FastAPI) -> None:
    exception_status_map: list[tuple[type[DomainError], int]] = [
        (EntityNotFoundError, status.HTTP_404_NOT_FOUND),
        (DuplicateEmailError, status.HTTP_409_CONFLICT),
        (DuplicateEventCodeError, status.HTTP_409_CONFLICT),
        (AuthenticationError, status.HTTP_401_UNAUTHORIZED),
        (AuthorizationError, status.HTTP_403_FORBIDDEN),
        (UnauthorizedBookingActionError, status.HTTP_403_FORBIDDEN),
        (InvalidTicketCountError, status.HTTP_400_BAD_REQUEST),
        (InsufficientSeatsError, status.HTTP_400_BAD_REQUEST),
        (PastEventBookingError, status.HTTP_400_BAD_REQUEST),
        (InvalidSeatAdditionError, status.HTTP_400_BAD_REQUEST),
        (BookingAlreadyCancelledError, status.HTTP_400_BAD_REQUEST),
    ]

    for exc_class, status_code in exception_status_map:
        # Factory binds status_code per iteration instead of closing over the loop variable
        def make_handler(code: int):
            async def handler(_request: Request, exc: DomainError):
                return JSONResponse(status_code=code, content={"detail": exc.message})

            return handler

        app.add_exception_handler(exc_class, make_handler(status_code))


def create_app() -> FastAPI:
    app = FastAPI(
        title="Event Ticket Booking System",
        version="1.0.0",
        lifespan=lifespan,
    )

    origins = [
        o.strip().rstrip("/") for o in settings.cors_origins.split(",") if o.strip()
    ]
    allow_all = origins == ["*"]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=not allow_all,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    _register_exception_handlers(app)
    app.include_router(auth.router)
    app.include_router(events.router)
    app.include_router(bookings.router)

    @app.get("/", tags=["Health"])
    async def root():
        return {"status": "ok", "docs": "/docs"}

    @app.get("/api/health", tags=["Health"])
    async def health_check():
        return {"status": "ok"}

    return app


app = create_app()
