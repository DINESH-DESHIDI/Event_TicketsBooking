import pytest
from httpx import ASGITransport, AsyncClient
from mongomock_motor import AsyncMongoMockClient

from app.main import create_app
from app.presentation.dependencies import get_database


@pytest.fixture
def mock_db():
    client = AsyncMongoMockClient()
    return client["event_ticket_booking_test"]


@pytest.fixture
async def client(mock_db):
    app = create_app()
    app.dependency_overrides[get_database] = lambda: mock_db
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest.fixture
async def user_token(client: AsyncClient) -> str:
    await client.post(
        "/api/auth/register",
        json={
            "name": "Alice User",
            "email": "alice@example.com",
            "password": "Password123!",
            "role": "user",
        },
    )
    resp = await client.post(
        "/api/auth/login",
        json={"email": "alice@example.com", "password": "Password123!"},
    )
    return resp.json()["access_token"]


@pytest.fixture
async def admin_token(client: AsyncClient) -> str:
    await client.post(
        "/api/auth/register",
        json={
            "name": "Admin User",
            "email": "admin@example.com",
            "password": "AdminPassword123!",
            "role": "admin",
        },
    )
    resp = await client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "AdminPassword123!"},
    )
    return resp.json()["access_token"]
