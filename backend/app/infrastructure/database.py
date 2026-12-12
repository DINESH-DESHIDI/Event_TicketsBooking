from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config import settings

_client: AsyncIOMotorClient | None = None


def get_mongo_client() -> AsyncIOMotorClient:
    global _client
    if _client is None:
        _client = AsyncIOMotorClient(
            settings.mongodb_url, serverSelectionTimeoutMS=5000
        )
    return _client


def get_db() -> AsyncIOMotorDatabase:
    return get_mongo_client()[settings.mongodb_db_name]


async def ensure_indexes(db: AsyncIOMotorDatabase) -> None:
    await db["users"].create_index("email", unique=True)
    await db["events"].create_index("event_code", unique=True)
    await db["events"].create_index("date_and_time")
    await db["bookings"].create_index("user_id")
    await db["bookings"].create_index("event_id")


async def close_mongo_client() -> None:
    global _client
    if _client is not None:
        _client.close()
        _client = None
