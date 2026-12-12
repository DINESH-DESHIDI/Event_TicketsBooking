import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_and_login_success(client: AsyncClient):
    register_resp = await client.post(
        "/api/auth/register",
        json={
            "name": "John Doe",
            "email": "john@example.com",
            "password": "StrongPassword1!",
            "role": "user",
        },
    )
    assert register_resp.status_code == 201
    data = register_resp.json()
    assert data["email"] == "john@example.com"
    assert data["role"] == "user"
    assert "password" not in data
    assert "hashed_password" not in data

    login_resp = await client.post(
        "/api/auth/login",
        json={"email": "john@example.com", "password": "StrongPassword1!"},
    )
    assert login_resp.status_code == 200
    token_data = login_resp.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"
    assert token_data["user"]["email"] == "john@example.com"


@pytest.mark.asyncio
async def test_register_duplicate_email_rejected(client: AsyncClient):
    payload = {
        "name": "Jane Doe",
        "email": "jane@example.com",
        "password": "Password123!",
        "role": "user",
    }
    first = await client.post("/api/auth/register", json=payload)
    assert first.status_code == 201

    second = await client.post("/api/auth/register", json=payload)
    assert second.status_code == 409
    assert "already" in second.json()["detail"].lower()


@pytest.mark.asyncio
async def test_login_invalid_credentials_rejected(client: AsyncClient):
    await client.post(
        "/api/auth/register",
        json={
            "name": "Bob",
            "email": "bob@example.com",
            "password": "CorrectPassword1!",
            "role": "user",
        },
    )
    resp = await client.post(
        "/api/auth/login",
        json={"email": "bob@example.com", "password": "WrongPassword!"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_protected_endpoint_requires_jwt_and_role(
    client: AsyncClient, user_token: str, admin_token: str
):
    unauth_resp = await client.get("/api/events")
    assert unauth_resp.status_code == 401

    user_create_resp = await client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {user_token}"},
        json={
            "event_code": "EVT-001",
            "name": "Tech Conf",
            "venue": "Main Hall",
            "category": "conference",
            "date_and_time": "2030-06-01T10:00:00Z",
            "ticket_price": 50.0,
            "seats_available": 100,
        },
    )
    assert user_create_resp.status_code == 403

    admin_create_resp = await client.post(
        "/api/events",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "event_code": "EVT-001",
            "name": "Tech Conf",
            "venue": "Main Hall",
            "category": "conference",
            "date_and_time": "2030-06-01T10:00:00Z",
            "ticket_price": 50.0,
            "seats_available": 100,
        },
    )
    assert admin_create_resp.status_code == 201
