from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"


class BookingStatus(str, Enum):
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


class EventCategory(str, Enum):
    CONCERT = "concert"
    CONFERENCE = "conference"
    SPORTS = "sports"
    THEATRE = "theatre"
    OTHER = "other"


def ensure_utc(dt: datetime) -> datetime:
    """Normalize naive datetimes to UTC so comparisons against utcnow never fail."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


@dataclass
class User:
    id: str | None
    name: str
    email: str
    hashed_password: str
    role: UserRole = UserRole.USER
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class Event:
    id: str | None
    event_code: str
    name: str
    venue: str
    category: str
    date_and_time: datetime
    ticket_price: float
    seats_available: int

    def is_upcoming(self, now: datetime | None = None) -> bool:
        current = ensure_utc(now or datetime.now(timezone.utc))
        return ensure_utc(self.date_and_time) > current


@dataclass
class Booking:
    id: str | None
    user_id: str
    event_id: str
    tickets: int
    total_price: float
    booked_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    status: BookingStatus = BookingStatus.CONFIRMED
    # Denormalized event summary fields for convenient display in "My Bookings"
    event_name: str | None = None
    event_code: str | None = None
    event_venue: str | None = None
    event_date_and_time: datetime | None = None
