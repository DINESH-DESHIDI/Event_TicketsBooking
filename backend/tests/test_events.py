from datetime import datetime, timedelta, timezone
import pytest
from httpx import AsyncClient


def _future_iso(days: int = 10) -> str:
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()


def _past_iso(days: int = 2) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()


@pytest.mark.asyncio
async def test_create_and_list_upcoming_events_excludes_past(
    client: AsyncClient, admin_token: str, user_token: str
):
    await client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "PAST-001",
            "name": "Past Concert",
            "venue": "Old Arena",
            "category": "concert",
            "date_and_time": _past_iso(3),
            "ticket_price": 40.0,
            "seats_available": 20,
        },
    )
    upcoming_resp = await client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "FUT-001",
            "name": "Future Concert",
            "venue": "Grand Arena",
            "category": "concert",
            "date_and_time": _future_iso(5),
            "ticket_price": 75.0,
            "seats_available": 100,
        },
    )
    assert upcoming_resp.status_code == 201

    list_resp = await client.get(
        "/api/events",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert list_resp.status_code == 200
    events = list_resp.json()
    assert len(events) == 1
    assert events[0]["event_code"] == "FUT-001"


@pytest.mark.asyncio
async def test_unique_event_code_enforced_on_create_and_update(
    client: AsyncClient, admin_token: str
):
    headers = {"Authorization": f"Bearer {admin_token}"}
    first = await client.post(
        "/api/events",
        headers=headers,
        json={
            "event_code": "CONF-101",
            "name": "PyCon",
            "venue": "Expo Center",
            "category": "conference",
            "date_and_time": _future_iso(15),
            "ticket_price": 120.0,
            "seats_available": 200,
        },
    )
    assert first.status_code == 201
    first_id = first.json()["id"]

    duplicate_create = await client.post(
        "/api/events",
        headers=headers,
        json={
            "event_code": "CONF-101",
            "name": "Another Conf",
            "venue": "Hall B",
            "category": "conference",
            "date_and_time": _future_iso(20),
            "ticket_price": 90.0,
            "seats_available": 50,
        },
    )
    assert duplicate_create.status_code == 409
    assert "event_code" in duplicate_create.json()["detail"].lower() or "code" in duplicate_create.json()["detail"].lower()

    second = await client.post(
        "/api/events",
        headers=headers,
        json={
            "event_code": "CONF-102",
            "name": "JS Conf",
            "venue": "Hall C",
            "category": "conference",
            "date_and_time": _future_iso(25),
            "ticket_price": 110.0,
            "seats_available": 150,
        },
    )
    assert second.status_code == 201
    second_id = second.json()["id"]

    # Updating second event to collide with CONF-101 must fail
    duplicate_update = await client.put(
        f"/api/events/{second_id}",
        headers=headers,
        json={
            "event_code": "CONF-101",
            "name": "JS Conf Updated",
            "venue": "Hall C",
            "category": "conference",
            "date_and_time": _future_iso(25),
            "ticket_price": 110.0,
            "seats_available": 150,
        },
    )
    assert duplicate_update.status_code == 409

    # Updating first event keeping its own event_code CONF-101 must succeed
    self_update = await client.put(
        f"/api/events/{first_id}",
        headers=headers,
        json={
            "event_code": "CONF-101",
            "name": "PyCon Global",
            "venue": "Expo Center",
            "category": "conference",
            "date_and_time": _future_iso(15),
            "ticket_price": 130.0,
            "seats_available": 200,
        },
    )
    assert self_update.status_code == 200
    assert self_update.json()["name"] == "PyCon Global"


@pytest.mark.asyncio
async def test_search_events_by_filters(
    client: AsyncClient, admin_token: str, user_token: str
):
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    user_headers = {"Authorization": f"Bearer {user_token}"}

    await client.post(
        "/api/events",
        headers=admin_headers,
        json={
            "event_code": "SPT-1",
            "name": "City Derby",
            "venue": "National Stadium",
            "category": "sports",
            "date_and_time": _future_iso(5),
            "ticket_price": 45.0,
            "seats_available": 500,
        },
    )
    await client.post(
        "/api/events",
        headers=admin_headers,
        json={
            "event_code": "THT-1",
            "name": "Hamlet Live",
            "venue": "Royal Theatre",
            "category": "theatre",
            "date_and_time": _future_iso(20),
            "ticket_price": 150.0,
            "seats_available": 80,
        },
    )

    by_category = await client.get(
        "/api/events/search?category=sports", headers=user_headers
    )
    assert by_category.status_code == 200
    assert [e["event_code"] for e in by_category.json()] == ["SPT-1"]

    by_name_and_venue = await client.get(
        "/api/events/search?name=hamlet&venue=royal", headers=user_headers
    )
    assert by_name_and_venue.status_code == 200
    assert [e["event_code"] for e in by_name_and_venue.json()] == ["THT-1"]

    by_price = await client.get(
        "/api/events/search?min_price=100&max_price=200", headers=user_headers
    )
    assert by_price.status_code == 200
    assert [e["event_code"] for e in by_price.json()] == ["THT-1"]

    by_date = await client.get(
        "/api/events/search",
        params={"start_date": _future_iso(1), "end_date": _future_iso(10)},
        headers=user_headers,
    )
    assert by_date.status_code == 200
    assert [e["event_code"] for e in by_date.json()] == ["SPT-1"]


@pytest.mark.asyncio
async def test_delete_event_admin_only(
    client: AsyncClient, admin_token: str, user_token: str
):
    created = await client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "DEL-1",
            "name": "Temp Event",
            "venue": "Studio 1",
            "category": "other",
            "date_and_time": _future_iso(8),
            "ticket_price": 25.0,
            "seats_available": 30,
        },
    )
    event_id = created.json()["id"]

    user_del = await client.delete(
        f"/api/events/{event_id}",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert user_del.status_code == 403

    admin_del = await client.delete(
        f"/api/events/{event_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert admin_del.status_code == 204
