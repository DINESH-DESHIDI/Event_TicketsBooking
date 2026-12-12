from datetime import datetime
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from app.domain.entities import Event, ensure_utc
from app.domain.exceptions import DuplicateEventCodeError
from app.domain.repositories import EventRepository


class MongoEventRepository(EventRepository):
    def __init__(self, db: AsyncIOMotorDatabase):
        self._collection = db["events"]

    @staticmethod
    def _to_entity(doc: dict) -> Event:
        return Event(
            id=str(doc["_id"]),
            event_code=doc["event_code"],
            name=doc["name"],
            venue=doc["venue"],
            category=doc["category"],
            date_and_time=ensure_utc(doc["date_and_time"]),
            ticket_price=float(doc["ticket_price"]),
            seats_available=int(doc["seats_available"]),
        )

    @staticmethod
    def _to_doc(event: Event) -> dict:
        return {
            "event_code": event.event_code,
            "name": event.name,
            "venue": event.venue,
            "category": event.category,
            "date_and_time": ensure_utc(event.date_and_time),
            "ticket_price": float(event.ticket_price),
            "seats_available": int(event.seats_available),
        }

    async def create(self, event: Event) -> Event:
        doc = self._to_doc(event)
        try:
            result = await self._collection.insert_one(doc)
        except DuplicateKeyError as exc:
            raise DuplicateEventCodeError(
                f"Event code '{event.event_code}' already exists."
            ) from exc
        doc["_id"] = result.inserted_id
        return self._to_entity(doc)

    async def get_by_id(self, event_id: str) -> Event | None:
        if not ObjectId.is_valid(event_id):
            return None
        doc = await self._collection.find_one({"_id": ObjectId(event_id)})
        return self._to_entity(doc) if doc else None

    async def get_by_code(self, event_code: str) -> Event | None:
        doc = await self._collection.find_one({"event_code": event_code})
        return self._to_entity(doc) if doc else None

    async def list_upcoming(self, now: datetime) -> list[Event]:
        cursor = self._collection.find(
            {"date_and_time": {"$gt": ensure_utc(now)}}
        ).sort("date_and_time", 1)
        docs = await cursor.to_list(length=500)
        return [self._to_entity(doc) for doc in docs]

    async def search(
        self,
        name: str | None = None,
        venue: str | None = None,
        category: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
    ) -> list[Event]:
        query: dict = {}
        if name:
            query["name"] = {"$regex": name, "$options": "i"}
        if venue:
            query["venue"] = {"$regex": venue, "$options": "i"}
        if category:
            query["category"] = {"$regex": f"^{category}$", "$options": "i"}

        if start_date is not None or end_date is not None:
            date_filter: dict = {}
            if start_date is not None:
                date_filter["$gte"] = ensure_utc(start_date)
            if end_date is not None:
                date_filter["$lte"] = ensure_utc(end_date)
            query["date_and_time"] = date_filter

        if min_price is not None or max_price is not None:
            price_filter: dict = {}
            if min_price is not None:
                price_filter["$gte"] = float(min_price)
            if max_price is not None:
                price_filter["$lte"] = float(max_price)
            query["ticket_price"] = price_filter

        cursor = self._collection.find(query).sort("date_and_time", 1)
        docs = await cursor.to_list(length=500)
        return [self._to_entity(doc) for doc in docs]

    async def update(self, event_id: str, event: Event) -> Event | None:
        if not ObjectId.is_valid(event_id):
            return None
        doc = self._to_doc(event)
        try:
            updated = await self._collection.find_one_and_update(
                {"_id": ObjectId(event_id)},
                {"$set": doc},
                return_document=ReturnDocument.AFTER,
            )
        except DuplicateKeyError as exc:
            raise DuplicateEventCodeError(
                f"Event code '{event.event_code}' already exists."
            ) from exc
        return self._to_entity(updated) if updated else None

    async def delete(self, event_id: str) -> bool:
        if not ObjectId.is_valid(event_id):
            return False
        result = await self._collection.delete_one({"_id": ObjectId(event_id)})
        return result.deleted_count > 0

    async def decrement_seats_if_available(
        self, event_id: str, tickets: int
    ) -> Event | None:
        if not ObjectId.is_valid(event_id):
            return None
        updated = await self._collection.find_one_and_update(
            {"_id": ObjectId(event_id), "seats_available": {"$gte": tickets}},
            {"$inc": {"seats_available": -tickets}},
            return_document=ReturnDocument.AFTER,
        )
        return self._to_entity(updated) if updated else None

    async def increment_seats(self, event_id: str, seats: int) -> Event | None:
        if not ObjectId.is_valid(event_id):
            return None
        updated = await self._collection.find_one_and_update(
            {"_id": ObjectId(event_id)},
            {"$inc": {"seats_available": seats}},
            return_document=ReturnDocument.AFTER,
        )
        return self._to_entity(updated) if updated else None
