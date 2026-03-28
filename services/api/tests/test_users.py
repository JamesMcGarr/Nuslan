"""Tests for user GDPR routes.

Uses FastAPI dependency overrides to mock auth and user services.
"""

from datetime import datetime
from unittest.mock import AsyncMock, MagicMock

import pytest
from httpx import ASGITransport, AsyncClient

from app.auth.firebase_middleware import get_current_user
from app.dependencies import get_user_service
from app.main import app
from app.models.user import User
from app.services.user_service import UserService

# ----- Fixtures -----


@pytest.fixture
def mock_user():
    return User(
        uid="google:12345",
        display_name="Test User",
        email="test@example.com",
        auth_provider="google",
        region="eu-west-1",
        created_at=datetime(2026, 1, 1),
        updated_at=datetime(2026, 1, 1),
        profile_complete=False,
        verified=False,
    )


@pytest.fixture
def mock_user_service(mock_user):
    svc = MagicMock(spec=UserService)
    svc.get_user = AsyncMock(return_value=mock_user)
    svc.get_or_create_user = AsyncMock(return_value=mock_user)
    svc.export_user_data = AsyncMock(return_value={"user": mock_user.model_dump()})
    svc.delete_user = AsyncMock()
    return svc


@pytest.fixture
def authenticated_user(mock_user):
    return {"uid": mock_user.uid, "email": mock_user.email}


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()


# ----- /api/v1/users/me/export -----


@pytest.mark.asyncio
async def test_export_unauthenticated(client: AsyncClient):
    """Unauthenticated export should return 401/403."""
    response = await client.get("/api/v1/users/me/export")
    assert response.status_code in (401, 403)


@pytest.mark.asyncio
async def test_export_user_data(
    client: AsyncClient,
    mock_user,
    mock_user_service,
    authenticated_user,
):
    """Authenticated export should return user data."""
    app.dependency_overrides[get_current_user] = lambda: authenticated_user
    app.dependency_overrides[get_user_service] = lambda: mock_user_service

    response = await client.get(
        "/api/v1/users/me/export",
        headers={"Authorization": "Bearer valid-test-token"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "user" in data


# ----- DELETE /api/v1/users/me -----


@pytest.mark.asyncio
async def test_delete_unauthenticated(client: AsyncClient):
    """Unauthenticated delete should return 401/403."""
    response = await client.delete("/api/v1/users/me")
    assert response.status_code in (401, 403)


@pytest.mark.asyncio
async def test_delete_user_account(client: AsyncClient, mock_user_service, authenticated_user):
    """Authenticated delete should succeed."""
    app.dependency_overrides[get_current_user] = lambda: authenticated_user
    app.dependency_overrides[get_user_service] = lambda: mock_user_service

    response = await client.delete(
        "/api/v1/users/me",
        headers={"Authorization": "Bearer valid-test-token"},
    )
    assert response.status_code == 200
    assert "deleted" in response.json()["message"].lower()
    mock_user_service.delete_user.assert_called_once_with(authenticated_user["uid"])
