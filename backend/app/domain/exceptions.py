class DomainError(Exception):
    """Base class for all domain-level business rule violations."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class EntityNotFoundError(DomainError):
    pass


class DuplicateEmailError(DomainError):
    pass


class AuthenticationError(DomainError):
    pass


class AuthorizationError(DomainError):
    pass


class DuplicateEventCodeError(DomainError):
    pass


class InvalidTicketCountError(DomainError):
    pass


class InsufficientSeatsError(DomainError):
    pass


class PastEventBookingError(DomainError):
    pass


class InvalidSeatAdditionError(DomainError):
    pass


class BookingAlreadyCancelledError(DomainError):
    pass


class UnauthorizedBookingActionError(DomainError):
    pass
