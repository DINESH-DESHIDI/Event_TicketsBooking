from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo.errors import DuplicateKeyError

from app.domain.entities import User, UserRole
from app.domain.exceptions import DuplicateEmailError
from app.domain.repositories import UserRepository


class MongoUserRepository(UserRepository):
    def __init__(self, db: AsyncIOMotorDatabase):
        self._collection = db["users"]

    @staticmethod
    def _to_entity(doc: dict) -> User:
        return User(
            id=str(doc["_id"]),
            name=doc["name"],
            email=doc["email"],
            hashed_password=doc["hashed_password"],
            role=UserRole(doc["role"]),
            created_at=doc["created_at"],
        )

    async def create(self, user: User) -> User:
        doc = {
            "name": user.name,
            "email": user.email.lower(),
            "hashed_password": user.hashed_password,
            "role": user.role.value,
            "created_at": user.created_at,
        }
        try:
            result = await self._collection.insert_one(doc)
        except DuplicateKeyError as exc:
            raise DuplicateEmailError("A user with this email already exists.") from exc
        doc["_id"] = result.inserted_id
        return self._to_entity(doc)

    async def get_by_email(self, email: str) -> User | None:
        doc = await self._collection.find_one({"email": email.lower()})
        return self._to_entity(doc) if doc else None

    async def get_by_id(self, user_id: str) -> User | None:
        if not ObjectId.is_valid(user_id):
            return None
        doc = await self._collection.find_one({"_id": ObjectId(user_id)})
        return self._to_entity(doc) if doc else None
