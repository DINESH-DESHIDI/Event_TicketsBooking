from abc import ABC, abstractmethod
from datetime import datetime

from app.domain.entities import Booking, Event, User


class UserRepository(ABC):
    @abstractmethod
    async def create(self, user: User) -> User: ...

    @abstractmethod
    async def get_by_email(self, email: str) -> User | None: ...

    @abstractmethod
    async def get_by_id(self, user_id: str) -> User | None: ...


class EventRepository(ABC):
    @abstractmethod
    async def create(self, event: Event) -> Event: ...

    @abstractmethod
    async def get_by_id(self, event_id: str) -> Event | None: ...

    @abstractmethod
    async def get_by_code(self, event_code: str) -> Event | None: ...

    @abstractmethod
    async def list_upcoming(self, now: datetime) -> list[Event]: ...

    @abstractmethod
    async def search(
        self,
        name: str | None = None,
        venue: str | None = None,
        category: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
    ) -> list[Event]: ...

    @abstractmethod
    async def update(self, event_id: str, event: Event) -> Event | None: ...

    @abstractmethod
    async def delete(self, event_id: str) -> bool: ...

    @abstractmethod
    async def decrement_seats_if_available(
        self, event_id: str, tickets: int
    ) -> Event | None: ...

    @abstractmethod
    async def increment_seats(self, event_id: str, seats: int) -> Event | None: ...


class BookingRepository(ABC):
    @abstractmethod
    async def create(self, booking: Booking) -> Booking: ...

    @abstractmethod
    async def get_by_id(self, booking_id: str) -> Booking | None: ...

    @abstractmethod
    async def list_by_user(self, user_id: str) -> list[Booking]: ...

    @abstractmethod
    async def mark_cancelled(self, booking_id: str) -> Booking | None: ...
