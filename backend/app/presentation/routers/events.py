from datetime import datetime
from fastapi import APIRouter, Depends, Query, status

from app.domain.entities import Event, User
from app.presentation.dependencies import (
    get_current_user,
    get_event_service,
    require_admin,
)
from app.presentation.schemas import (
    EventCreateRequest,
    EventResponse,
    EventUpdateRequest,
)
from app.services.event_service import EventService

router = APIRouter(prefix="/api/events", tags=["Events"])


def _to_event_response(event: Event) -> EventResponse:
    return EventResponse(
        id=event.id or "",
        event_code=event.event_code,
        name=event.name,
        venue=event.venue,
        category=event.category,
        date_and_time=event.date_and_time,
        ticket_price=event.ticket_price,
        seats_available=event.seats_available,
    )


@router.post(
    "",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_event(
    payload: EventCreateRequest,
    _admin: User = Depends(require_admin),
    event_service: EventService = Depends(get_event_service),
):
    event = await event_service.create_event(
        event_code=payload.event_code,
        name=payload.name,
        venue=payload.venue,
        category=payload.category,
        date_and_time=payload.date_and_time,
        ticket_price=payload.ticket_price,
        seats_available=payload.seats_available,
    )
    return _to_event_response(event)


@router.get("", response_model=list[EventResponse])
async def list_upcoming_events(
    _user: User = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service),
):
    events = await event_service.list_upcoming_events()
    return [_to_event_response(event) for event in events]


# Registered before /{event_id} so 'search' is not treated as an event ID
@router.get("/search", response_model=list[EventResponse])
async def search_events(
    name: str | None = Query(default=None),
    venue: str | None = Query(default=None),
    category: str | None = Query(default=None),
    start_date: datetime | None = Query(default=None),
    end_date: datetime | None = Query(default=None),
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    _user: User = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service),
):
    events = await event_service.search_events(
        name=name,
        venue=venue,
        category=category,
        start_date=start_date,
        end_date=end_date,
        min_price=min_price,
        max_price=max_price,
    )
    return [_to_event_response(event) for event in events]


@router.put("/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: str,
    payload: EventUpdateRequest,
    _admin: User = Depends(require_admin),
    event_service: EventService = Depends(get_event_service),
):
    event = await event_service.update_event(
        event_id=event_id,
        event_code=payload.event_code,
        name=payload.name,
        venue=payload.venue,
        category=payload.category,
        date_and_time=payload.date_and_time,
        ticket_price=payload.ticket_price,
        seats_available=payload.seats_available,
    )
    return _to_event_response(event)


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event(
    event_id: str,
    _admin: User = Depends(require_admin),
    event_service: EventService = Depends(get_event_service),
):
    await event_service.delete_event(event_id)
