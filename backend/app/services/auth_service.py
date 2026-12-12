from app.domain.entities import User, UserRole
from app.domain.exceptions import AuthenticationError, DuplicateEmailError
from app.domain.repositories import UserRepository
from app.infrastructure.security import (
    create_access_token,
    hash_password,
    verify_password,
)


class AuthService:
    """Handles user registration, credential checks, and JWT issuance."""

    def __init__(self, user_repo: UserRepository):
        self._user_repo = user_repo

    async def register(
        self, name: str, email: str, password: str, role: UserRole = UserRole.USER
    ) -> User:
        # Lowercase email so duplicate checks are case-insensitive
        normalized_email = email.strip().lower()
        existing = await self._user_repo.get_by_email(normalized_email)
        if existing is not None:
            raise DuplicateEmailError("A user with this email already exists.")

        user = User(
            id=None,
            name=name.strip(),
            email=normalized_email,
            hashed_password=hash_password(password),
            role=role,
        )
        return await self._user_repo.create(user)

    async def login(self, email: str, password: str) -> tuple[str, User]:
        normalized_email = email.strip().lower()
        user = await self._user_repo.get_by_email(normalized_email)
        if user is None or not verify_password(password, user.hashed_password):
            raise AuthenticationError("Invalid email or password.")

        token = create_access_token(
            user_id=user.id or "",
            email=user.email,
            role=user.role.value,
        )
        return token, user
