"""Tests for auth routes.

Uses FastAPI dependency overrides to mock Firebase and user services.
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
    """Override get_current_user to return a fake decoded token."""
    return {"uid": mock_user.uid, "email": mock_user.email}


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    # Clean up overrides after each test
    app.dependency_overrides.clear()


# ----- /api/v1/auth/me tests -----


@pytest.mark.asyncio
async def test_me_unauthenticated(client: AsyncClient):
    """Unauthenticated requests to /me should return 401 or 403."""
    response = await client.get("/api/v1/auth/me")
    assert response.status_code in (401, 403)


@pytest.mark.asyncio
async def test_me_invalid_token(client: AsyncClient):
    """Invalid Bearer token should return 401."""
    response = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid-token"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_me_valid_token(
    client: AsyncClient,
    mock_user,
    mock_user_service,
    authenticated_user,
):
    """Valid token should return user info."""
    app.dependency_overrides[get_current_user] = lambda: authenticated_user
    app.dependency_overrides[get_user_service] = lambda: mock_user_service

    response = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer valid-test-token"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["uid"] == mock_user.uid
    assert data["email"] == mock_user.email
    assert data["display_name"] == mock_user.display_name
    assert data["auth_provider"] == "google"
    assert data["profile_complete"] is False


@pytest.mark.asyncio
async def test_me_user_not_found(client: AsyncClient, mock_user_service):
    """Valid token but no user record should return 404."""
    app.dependency_overrides[get_current_user] = lambda: {"uid": "nonexistent", "email": "x@y.com"}
    mock_user_service.get_user = AsyncMock(return_value=None)
    app.dependency_overrides[get_user_service] = lambda: mock_user_service

    response = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer valid-test-token"},
    )
    assert response.status_code == 404


# ----- /api/v1/auth/callback tests -----


@pytest.mark.asyncio
async def test_callback_unsupported_provider(client: AsyncClient, mock_user_service):
    """Unsupported provider should return 400."""
    app.dependency_overrides[get_user_service] = lambda: mock_user_service

    response = await client.post(
        "/api/v1/auth/callback",
        json={
            "provider": "instagram",
            "code": "test-code",
            "redirect_uri": "com.nuslan.app://",
        },
    )
    assert response.status_code == 400
    assert "Unsupported provider" in response.json()["detail"]


@pytest.mark.asyncio
async def test_callback_missing_fields(client: AsyncClient, mock_user_service):
    """Missing required fields should return 422."""
    app.dependency_overrides[get_user_service] = lambda: mock_user_service

    response = await client.post(
        "/api/v1/auth/callback",
        json={"provider": "google"},
    )
    assert response.status_code == 422
