from datetime import datetime, timedelta, timezone
import pytest
from httpx import AsyncClient


def _future_iso(days: int = 10) -> str:
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()


def _past_iso(days: int = 2) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()


async def _create_event(
    client: AsyncClient,
    admin_token: str,
    code: str = "BK-001",
    date_iso: str | None = None,
    price: float = 50.0,
    seats: int = 10,
) -> dict:
    resp = await client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": code,
            "name": f"Event {code}",
            "venue": "Arena",
            "category": "concert",
            "date_and_time": date_iso or _future_iso(5),
            "ticket_price": price,
            "seats_available": seats,
        },
    )
    assert resp.status_code == 201
    return resp.json()


@pytest.mark.asyncio
async def test_valid_booking_decreases_seats_and_records_total_price(
    client: AsyncClient, admin_token: str, user_token: str
):
    event = await _create_event(client, admin_token, code="BK-100", price=42.5, seats=10)
    event_id = event["id"]

    book_resp = await client.post(
        f"/api/events/{event_id}/book",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"tickets": 3},
    )
    assert book_resp.status_code == 201
    booking = book_resp.json()
    assert booking["event_id"] == event_id
    assert booking["tickets"] == 3
    assert booking["total_price"] == 127.5
    assert booking["status"] == "confirmed"
    assert "booked_at" in booking

    events_resp = await client.get(
        "/api/events", headers={"Authorization": f"Bearer {user_token}"}
    )
    updated_event = next(e for e in events_resp.json() if e["id"] == event_id)
    assert updated_event["seats_available"] == 7


@pytest.mark.asyncio
@pytest.mark.parametrize("invalid_tickets", [0, -2, 11])
async def test_invalid_ticket_count_rejected_without_changing_seats(
    client: AsyncClient, admin_token: str, user_token: str, invalid_tickets: int
):
    event = await _create_event(client, admin_token, code=f"INV-{invalid_tickets}", seats=10)
    event_id = event["id"]

    resp = await client.post(
        f"/api/events/{event_id}/book",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"tickets": invalid_tickets},
    )
    assert resp.status_code == 400

    events_resp = await client.get(
        "/api/events", headers={"Authorization": f"Bearer {user_token}"}
    )
    unchanged = next(e for e in events_resp.json() if e["id"] == event_id)
    assert unchanged["seats_available"] == 10


@pytest.mark.asyncio
async def test_cannot_book_past_event(
    client: AsyncClient, admin_token: str, user_token: str
):
    past_event = await _create_event(
        client, admin_token, code="PAST-BK", date_iso=_past_iso(1), seats=15
    )

    resp = await client.post(
        f"/api/events/{past_event['id']}/book",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"tickets": 2},
    )
    assert resp.status_code == 400
    assert "past" in resp.json()["detail"].lower()


@pytest.mark.asyncio
async def test_add_seats_admin_only(
    client: AsyncClient, admin_token: str, user_token: str
):
    event = await _create_event(client, admin_token, code="SEATS-1", seats=5)
    event_id = event["id"]

    user_resp = await client.post(
        f"/api/events/{event_id}/add-seats",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"seats": 20},
    )
    assert user_resp.status_code == 403

    invalid_resp = await client.post(
        f"/api/events/{event_id}/add-seats",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"seats": 0},
    )
    assert invalid_resp.status_code == 400

    admin_resp = await client.post(
        f"/api/events/{event_id}/add-seats",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"seats": 20},
    )
    assert admin_resp.status_code == 200
    assert admin_resp.json()["seats_available"] == 25


@pytest.mark.asyncio
async def test_cancel_booking_owner_only_no_double_cancel_restores_seats(
    client: AsyncClient, admin_token: str, user_token: str
):
    event = await _create_event(client, admin_token, code="CXL-1", seats=10)
    event_id = event["id"]

    book_resp = await client.post(
        f"/api/events/{event_id}/book",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"tickets": 4},
    )
    assert book_resp.status_code == 201
    booking_id = book_resp.json()["id"]

    # Another user (admin) cannot cancel someone else's booking
    other_cancel = await client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert other_cancel.status_code == 403

    # Owner cancels booking
    owner_cancel = await client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert owner_cancel.status_code == 200
    assert owner_cancel.json()["status"] == "cancelled"

    # Seats are restored to 10
    events_resp = await client.get(
        "/api/events", headers={"Authorization": f"Bearer {user_token}"}
    )
    restored = next(e for e in events_resp.json() if e["id"] == event_id)
    assert restored["seats_available"] == 10

    # Double cancellation rejected
    second_cancel = await client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert second_cancel.status_code == 400

    # My bookings lists the cancelled booking
    my_bookings = await client.get(
        "/api/bookings/me", headers={"Authorization": f"Bearer {user_token}"}
    )
    assert my_bookings.status_code == 200
    assert len(my_bookings.json()) == 1
    assert my_bookings.json()[0]["status"] == "cancelled"


@pytest.mark.asyncio
async def test_cannot_cancel_after_event_started(
    client: AsyncClient, admin_token: str, user_token: str
):
    event = await _create_event(
        client, admin_token, code="CXL-PAST", date_iso=_future_iso(1), seats=10
    )
    event_id = event["id"]

    book_resp = await client.post(
        f"/api/events/{event_id}/book",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"tickets": 2},
    )
    assert book_resp.status_code == 201
    booking_id = book_resp.json()["id"]

    # Admin updates event date to the past (simulating time passing)
    update_resp = await client.put(
        f"/api/events/{event_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "CXL-PAST",
            "name": "Event CXL-PAST",
            "venue": "Arena",
            "category": "concert",
            "date_and_time": _past_iso(1),
            "ticket_price": 50.0,
            "seats_available": 8,
        },
    )
    assert update_resp.status_code == 200

    cancel_resp = await client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert cancel_resp.status_code == 400
    assert "started" in cancel_resp.json()["detail"].lower() or "past" in cancel_resp.json()["detail"].lower()
