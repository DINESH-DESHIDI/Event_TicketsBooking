from datetime import datetime, timezone

from app.domain.entities import Event, ensure_utc
from app.domain.exceptions import DuplicateEventCodeError, EntityNotFoundError
from app.domain.repositories import EventRepository


class EventService:
    """Coordinates event lifecycle rules, search, and unique event code checks."""

    def __init__(self, event_repo: EventRepository):
        self._event_repo = event_repo

    async def create_event(
        self,
        event_code: str,
        name: str,
        venue: str,
        category: str,
        date_and_time: datetime,
        ticket_price: float,
        seats_available: int,
    ) -> Event:
        normalized_code = event_code.strip().upper()
        existing = await self._event_repo.get_by_code(normalized_code)
        if existing is not None:
            raise DuplicateEventCodeError(
                f"Event code '{normalized_code}' already exists."
            )

        event = Event(
            id=None,
            event_code=normalized_code,
            name=name.strip(),
            venue=venue.strip(),
            category=category.strip().lower(),
            date_and_time=ensure_utc(date_and_time),
            ticket_price=ticket_price,
            seats_available=seats_available,
        )
        return await self._event_repo.create(event)

    async def list_upcoming_events(self) -> list[Event]:
        return await self._event_repo.list_upcoming(datetime.now(timezone.utc))

    async def search_events(
        self,
        name: str | None = None,
        venue: str | None = None,
        category: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
    ) -> list[Event]:
        return await self._event_repo.search(
            name=name,
            venue=venue,
            category=category,
            start_date=start_date,
            end_date=end_date,
            min_price=min_price,
            max_price=max_price,
        )

    async def update_event(
        self,
        event_id: str,
        event_code: str,
        name: str,
        venue: str,
        category: str,
        date_and_time: datetime,
        ticket_price: float,
        seats_available: int,
    ) -> Event:
        existing = await self._event_repo.get_by_id(event_id)
        if existing is None:
            raise EntityNotFoundError("Event not found.")

        normalized_code = event_code.strip().upper()
        code_owner = await self._event_repo.get_by_code(normalized_code)
        # Allow an event to keep its own code on update, but block collisions with other events
        if code_owner is not None and code_owner.id != event_id:
            raise DuplicateEventCodeError(
                f"Event code '{normalized_code}' already exists."
            )

        updated_event = Event(
            id=event_id,
            event_code=normalized_code,
            name=name.strip(),
            venue=venue.strip(),
            category=category.strip().lower(),
            date_and_time=ensure_utc(date_and_time),
            ticket_price=ticket_price,
            seats_available=seats_available,
        )
        result = await self._event_repo.update(event_id, updated_event)
        if result is None:
            raise EntityNotFoundError("Event not found.")
        return result

    async def delete_event(self, event_id: str) -> None:
        deleted = await self._event_repo.delete(event_id)
        if not deleted:
            raise EntityNotFoundError("Event not found.")
