from datetime import datetime
from pydantic import BaseModel, EmailStr, Field

from app.domain.entities import BookingStatus, UserRole


class RegisterRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)
    role: UserRole = UserRole.USER


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)


class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    role: UserRole


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class EventCreateRequest(BaseModel):
    event_code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=150)
    venue: str = Field(min_length=1, max_length=150)
    category: str = Field(min_length=1, max_length=50)
    date_and_time: datetime
    ticket_price: float = Field(ge=0)
    seats_available: int = Field(ge=0)


class EventUpdateRequest(BaseModel):
    event_code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=150)
    venue: str = Field(min_length=1, max_length=150)
    category: str = Field(min_length=1, max_length=50)
    date_and_time: datetime
    ticket_price: float = Field(ge=0)
    seats_available: int = Field(ge=0)


class EventResponse(BaseModel):
    id: str
    event_code: str
    name: str
    venue: str
    category: str
    date_and_time: datetime
    ticket_price: float
    seats_available: int


class BookTicketsRequest(BaseModel):
    tickets: int


class AddSeatsRequest(BaseModel):
    seats: int


class BookingResponse(BaseModel):
    id: str
    user_id: str
    event_id: str
    tickets: int
    total_price: float
    booked_at: datetime
    status: BookingStatus
    event_name: str | None = None
    event_code: str | None = None
    event_venue: str | None = None
    event_date_and_time: datetime | None = None
