from fastapi import APIRouter, Depends, status

from app.domain.entities import Booking, User
from app.presentation.dependencies import (
    get_booking_service,
    get_current_user,
    require_admin,
)
from app.presentation.routers.events import _to_event_response
from app.presentation.schemas import (
    AddSeatsRequest,
    BookingResponse,
    BookTicketsRequest,
    EventResponse,
)
from app.services.booking_service import BookingService

router = APIRouter(prefix="/api", tags=["Bookings"])


def _to_booking_response(booking: Booking) -> BookingResponse:
    return BookingResponse(
        id=booking.id or "",
        user_id=booking.user_id,
        event_id=booking.event_id,
        tickets=booking.tickets,
        total_price=booking.total_price,
        booked_at=booking.booked_at,
        status=booking.status,
        event_name=booking.event_name,
        event_code=booking.event_code,
        event_venue=booking.event_venue,
        event_date_and_time=booking.event_date_and_time,
    )


@router.post(
    "/events/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
async def book_tickets(
    event_id: str,
    payload: BookTicketsRequest,
    current_user: User = Depends(get_current_user),
    booking_service: BookingService = Depends(get_booking_service),
):
    booking = await booking_service.book_tickets(
        user_id=current_user.id or "",
        event_id=event_id,
        tickets=payload.tickets,
    )
    return _to_booking_response(booking)


@router.post("/events/{event_id}/add-seats", response_model=EventResponse)
async def add_seats(
    event_id: str,
    payload: AddSeatsRequest,
    _admin: User = Depends(require_admin),
    booking_service: BookingService = Depends(get_booking_service),
):
    event = await booking_service.add_seats(event_id=event_id, seats=payload.seats)
    return _to_event_response(event)


@router.get("/bookings/me", response_model=list[BookingResponse])
async def my_bookings(
    current_user: User = Depends(get_current_user),
    booking_service: BookingService = Depends(get_booking_service),
):
    bookings = await booking_service.get_user_bookings(current_user.id or "")
    return [_to_booking_response(b) for b in bookings]


@router.post("/bookings/{booking_id}/cancel", response_model=BookingResponse)
async def cancel_booking(
    booking_id: str,
    current_user: User = Depends(get_current_user),
    booking_service: BookingService = Depends(get_booking_service),
):
    booking = await booking_service.cancel_booking(
        booking_id=booking_id,
        user_id=current_user.id or "",
    )
    return _to_booking_response(booking)
