import asyncio
from datetime import datetime, timedelta, timezone

from app.domain.exceptions import DuplicateEventCodeError
from app.infrastructure.database import close_mongo_client, ensure_indexes, get_db
from app.infrastructure.mongo_event_repository import MongoEventRepository
from app.services.event_service import EventService


def _future(days: int, hour: int = 18) -> datetime:
    base = datetime.now(timezone.utc) + timedelta(days=days)
    return base.replace(hour=hour, minute=0, second=0, microsecond=0)


DEMO_EVENTS = [
    {
        "event_code": "CON-2026-01",
        "name": "Midnight Synthwave Live",
        "venue": "Grand Civic Arena",
        "category": "concert",
        "date_and_time": _future(7, 20),
        "ticket_price": 65.00,
        "seats_available": 120,
    },
    {
        "event_code": "CONF-2026-02",
        "name": "Cloud & AI Builders Summit",
        "venue": "Metro Convention Center",
        "category": "conference",
        "date_and_time": _future(14, 9),
        "ticket_price": 149.00,
        "seats_available": 250,
    },
    {
        "event_code": "SPT-2026-03",
        "name": "Premier City Derby",
        "venue": "National Stadium",
        "category": "sports",
        "date_and_time": _future(21, 17),
        "ticket_price": 55.00,
        "seats_available": 400,
    },
    {
        "event_code": "THT-2026-04",
        "name": "The Phantom Encore",
        "venue": "Royal Lyric Theatre",
        "category": "theatre",
        "date_and_time": _future(28, 19),
        "ticket_price": 85.00,
        "seats_available": 75,
    },
    {
        "event_code": "CON-2026-05",
        "name": "Acoustic Sunset Sessions",
        "venue": "Harbor Amphitheatre",
        "category": "concert",
        "date_and_time": _future(35, 18),
        "ticket_price": 40.00,
        "seats_available": 0,
    },
    {
        "event_code": "OTH-2026-06",
        "name": "Indie Food & Makers Festival",
        "venue": "Central Pavilion",
        "category": "other",
        "date_and_time": _future(42, 11),
        "ticket_price": 25.00,
        "seats_available": 180,
    },
]


async def seed_demo_events() -> None:
    db = get_db()
    await ensure_indexes(db)
    service = EventService(MongoEventRepository(db))

    inserted = 0
    skipped = 0
    for item in DEMO_EVENTS:
        try:
            await service.create_event(**item)
            inserted += 1
        except DuplicateEventCodeError:
            skipped += 1

    print(f"Demo events seeded: {inserted} inserted, {skipped} already existed.")
    await close_mongo_client()


if __name__ == "__main__":
    asyncio.run(seed_demo_events())
