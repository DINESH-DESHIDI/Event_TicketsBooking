from datetime import datetime, timezone

from app.domain.entities import Booking, BookingStatus, Event
from app.domain.exceptions import (
    BookingAlreadyCancelledError,
    EntityNotFoundError,
    InsufficientSeatsError,
    InvalidSeatAdditionError,
    InvalidTicketCountError,
    PastEventBookingError,
    UnauthorizedBookingActionError,
)
from app.domain.repositories import BookingRepository, EventRepository


class BookingService:
    """Enforces ticket booking limits, past-event guards, and cancellation rules."""

    def __init__(
        self, booking_repo: BookingRepository, event_repo: EventRepository
    ):
        self._booking_repo = booking_repo
        self._event_repo = event_repo

    async def book_tickets(
        self, user_id: str, event_id: str, tickets: int
    ) -> Booking:
        # Reject bools explicitly because bool is a subclass of int in Python
        if not isinstance(tickets, int) or isinstance(tickets, bool) or tickets < 1:
            raise InvalidTicketCountError(
                "Ticket count must be a whole number of at least 1."
            )

        event = await self._event_repo.get_by_id(event_id)
        if event is None:
            raise EntityNotFoundError("Event not found.")

        if not event.is_upcoming():
            raise PastEventBookingError("Cannot book tickets for a past event.")

        if tickets > event.seats_available:
            raise InsufficientSeatsError(
                f"Only {event.seats_available} seat(s) available."
            )

        # Atomic conditional decrement guards against concurrent overbooking
        updated_event = await self._event_repo.decrement_seats_if_available(
            event_id, tickets
        )
        if updated_event is None:
            raise InsufficientSeatsError("Not enough seats available.")

        booking = Booking(
            id=None,
            user_id=user_id,
            event_id=event_id,
            tickets=tickets,
            total_price=round(event.ticket_price * tickets, 2),
            booked_at=datetime.now(timezone.utc),
            status=BookingStatus.CONFIRMED,
            event_name=event.name,
            event_code=event.event_code,
            event_venue=event.venue,
            event_date_and_time=event.date_and_time,
        )
        return await self._booking_repo.create(booking)

    async def add_seats(self, event_id: str, seats: int) -> Event:
        if not isinstance(seats, int) or isinstance(seats, bool) or seats < 1:
            raise InvalidSeatAdditionError(
                "Seats to add must be a whole number of at least 1."
            )

        updated = await self._event_repo.increment_seats(event_id, seats)
        if updated is None:
            raise EntityNotFoundError("Event not found.")
        return updated

    async def get_user_bookings(self, user_id: str) -> list[Booking]:
        return await self._booking_repo.list_by_user(user_id)

    async def cancel_booking(self, booking_id: str, user_id: str) -> Booking:
        booking = await self._booking_repo.get_by_id(booking_id)
        if booking is None:
            raise EntityNotFoundError("Booking not found.")

        if booking.user_id != user_id:
            raise UnauthorizedBookingActionError(
                "You can only cancel your own bookings."
            )

        if booking.status == BookingStatus.CANCELLED:
            raise BookingAlreadyCancelledError("Booking is already cancelled.")

        event = await self._event_repo.get_by_id(booking.event_id)
        if event is not None and not event.is_upcoming():
            raise PastEventBookingError(
                "Cannot cancel a booking after the event has started."
            )

        cancelled = await self._booking_repo.mark_cancelled(booking_id)
        if cancelled is None:
            raise BookingAlreadyCancelledError("Booking is already cancelled.")

        if event is not None:
            await self._event_repo.increment_seats(booking.event_id, booking.tickets)

        return cancelled
