from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ReturnDocument

from app.domain.entities import Booking, BookingStatus, ensure_utc
from app.domain.repositories import BookingRepository


class MongoBookingRepository(BookingRepository):
    def __init__(self, db: AsyncIOMotorDatabase):
        self._collection = db["bookings"]

    @staticmethod
    def _to_entity(doc: dict) -> Booking:
        event_dt = doc.get("event_date_and_time")
        return Booking(
            id=str(doc["_id"]),
            user_id=doc["user_id"],
            event_id=doc["event_id"],
            tickets=int(doc["tickets"]),
            total_price=float(doc["total_price"]),
            booked_at=ensure_utc(doc["booked_at"]),
            status=BookingStatus(doc["status"]),
            event_name=doc.get("event_name"),
            event_code=doc.get("event_code"),
            event_venue=doc.get("event_venue"),
            event_date_and_time=ensure_utc(event_dt) if event_dt else None,
        )

    async def create(self, booking: Booking) -> Booking:
        doc = {
            "user_id": booking.user_id,
            "event_id": booking.event_id,
            "tickets": int(booking.tickets),
            "total_price": float(booking.total_price),
            "booked_at": ensure_utc(booking.booked_at),
            "status": booking.status.value,
            "event_name": booking.event_name,
            "event_code": booking.event_code,
            "event_venue": booking.event_venue,
            "event_date_and_time": (
                ensure_utc(booking.event_date_and_time)
                if booking.event_date_and_time
                else None
            ),
        }
        result = await self._collection.insert_one(doc)
        doc["_id"] = result.inserted_id
        return self._to_entity(doc)

    async def get_by_id(self, booking_id: str) -> Booking | None:
        if not ObjectId.is_valid(booking_id):
            return None
        doc = await self._collection.find_one({"_id": ObjectId(booking_id)})
        return self._to_entity(doc) if doc else None

    async def list_by_user(self, user_id: str) -> list[Booking]:
        cursor = self._collection.find({"user_id": user_id}).sort("booked_at", -1)
        docs = await cursor.to_list(length=500)
        return [self._to_entity(doc) for doc in docs]

    async def mark_cancelled(self, booking_id: str) -> Booking | None:
        if not ObjectId.is_valid(booking_id):
            return None
        # Conditional filter prevents double cancellation under concurrent requests
        updated = await self._collection.find_one_and_update(
            {
                "_id": ObjectId(booking_id),
                "status": BookingStatus.CONFIRMED.value,
            },
            {"$set": {"status": BookingStatus.CANCELLED.value}},
            return_document=ReturnDocument.AFTER,
        )
        return self._to_entity(updated) if updated else None
