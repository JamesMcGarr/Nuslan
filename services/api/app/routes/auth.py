import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from firebase_admin import auth as firebase_auth

from app.auth.firebase_middleware import get_current_user
from app.config import settings
from app.dependencies import get_user_service
from app.models.auth import AuthCallbackRequest, AuthResponse
from app.services.user_service import UserService

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/callback", response_model=AuthResponse)
async def auth_callback(
    request: AuthCallbackRequest,
    user_service: UserService = Depends(get_user_service),  # noqa: B008
):
    """Exchange OAuth authorization code for Firebase custom token.

    Flow:
    1. Mobile app gets auth code from OAuth provider (Google, Apple, etc.)
    2. Mobile sends code to this endpoint
    3. Backend exchanges code for provider tokens
    4. Backend verifies identity and extracts user info
    5. Backend creates/updates user in Firestore
    6. Backend issues a Firebase custom token
    7. Mobile uses custom token for subsequent API calls
    """
    # Exchange auth code with the OAuth provider
    user_info = await _exchange_and_get_user_info(request)

    # Create or update user in our database
    user = await user_service.get_or_create_user(
        uid=user_info["uid"],
        email=user_info["email"],
        display_name=user_info["display_name"],
        auth_provider=request.provider,
        region=settings.default_region,
    )

    # Create a Firebase custom token for the user
    custom_token = firebase_auth.create_custom_token(user.uid)

    return AuthResponse(
        token=custom_token.decode("utf-8") if isinstance(custom_token, bytes) else custom_token,
        user={
            "uid": user.uid,
            "email": user.email,
            "display_name": user.display_name,
            "auth_provider": user.auth_provider,
            "region": user.region,
            "profile_complete": user.profile_complete,
        },
    )


@router.get("/me")
async def get_me(
    current_user: dict = Depends(get_current_user),  # noqa: B008
    user_service: UserService = Depends(get_user_service),  # noqa: B008
):
    """Get current authenticated user's info."""
    user = await user_service.get_user(current_user["uid"])
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return {
        "uid": user.uid,
        "email": user.email,
        "display_name": user.display_name,
        "auth_provider": user.auth_provider,
        "region": user.region,
        "profile_complete": user.profile_complete,
        "verified": user.verified,
        "created_at": user.created_at.isoformat(),
    }


async def _exchange_and_get_user_info(request: AuthCallbackRequest) -> dict:
    """Exchange OAuth code with provider and extract user info.

    This is a server-side code exchange — the client secret never leaves the backend.
    """
    from app.auth.oauth_providers import OAUTH_PROVIDERS

    provider_config = OAUTH_PROVIDERS.get(request.provider)
    if not provider_config:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported provider: {request.provider}",
        )

    if request.provider == "google":
        return await _exchange_google(request, provider_config)
    elif request.provider == "apple":
        return await _exchange_apple(request, provider_config)
    elif request.provider == "facebook":
        return await _exchange_facebook(request, provider_config)
    elif request.provider == "twitter":
        return await _exchange_twitter(request, provider_config)
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Provider not yet implemented: {request.provider}",
        )


async def _exchange_google(request: AuthCallbackRequest, config: dict) -> dict:
    """Exchange Google auth code for user info."""
    async with httpx.AsyncClient() as client:
        # Exchange code for tokens
        token_response = await client.post(
            config["token_endpoint"],
            data={
                "grant_type": "authorization_code",
                "code": request.code,
                "redirect_uri": request.redirect_uri,
                "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret,
                "code_verifier": request.code_verifier,
            },
        )
        if token_response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Failed to exchange Google auth code",
            )
        tokens = token_response.json()

        # Get user info
        userinfo_response = await client.get(
            config["userinfo_endpoint"],
            headers={"Authorization": f"Bearer {tokens['access_token']}"},
        )
        if userinfo_response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Failed to get Google user info",
            )
        userinfo = userinfo_response.json()

    return {
        "uid": f"google:{userinfo['sub']}",
        "email": userinfo.get("email", ""),
        "display_name": userinfo.get("name", ""),
    }


async def _exchange_apple(request: AuthCallbackRequest, config: dict) -> dict:
    """Exchange Apple auth code for user info."""
    async with httpx.AsyncClient() as client:
        token_response = await client.post(
            config["token_endpoint"],
            data={
                "grant_type": "authorization_code",
                "code": request.code,
                "redirect_uri": request.redirect_uri,
                "client_id": settings.apple_client_id,
                "client_secret": settings.apple_client_secret,
            },
        )
        if token_response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Failed to exchange Apple auth code",
            )
        tokens = token_response.json()

    # Decode the ID token to get user info (Apple doesn't have a userinfo endpoint)
    import base64
    import json

    id_token = tokens.get("id_token", "")
    # Decode JWT payload (second segment) without verifying — we trust Apple's TLS
    payload = id_token.split(".")[1]
    # Add padding
    payload += "=" * (4 - len(payload) % 4)
    claims = json.loads(base64.urlsafe_b64decode(payload))

    return {
        "uid": f"apple:{claims['sub']}",
        "email": claims.get("email", ""),
        "display_name": claims.get("name", claims.get("email", "").split("@")[0]),
    }


async def _exchange_facebook(request: AuthCallbackRequest, config: dict) -> dict:
    """Exchange Facebook auth code for user info."""
    async with httpx.AsyncClient() as client:
        token_response = await client.get(
            config["token_endpoint"],
            params={
                "code": request.code,
                "redirect_uri": request.redirect_uri,
                "client_id": settings.facebook_client_id,
                "client_secret": settings.facebook_client_secret,
            },
        )
        if token_response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Failed to exchange Facebook auth code",
            )
        tokens = token_response.json()

        userinfo_response = await client.get(
            config["userinfo_endpoint"],
            params={"access_token": tokens["access_token"]},
        )
        if userinfo_response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Failed to get Facebook user info",
            )
        userinfo = userinfo_response.json()

    return {
        "uid": f"facebook:{userinfo['id']}",
        "email": userinfo.get("email", ""),
        "display_name": userinfo.get("name", ""),
    }


async def _exchange_twitter(request: AuthCallbackRequest, config: dict) -> dict:
    """Exchange Twitter/X auth code for user info."""
    async with httpx.AsyncClient() as client:
        token_response = await client.post(
            config["token_endpoint"],
            data={
                "grant_type": "authorization_code",
                "code": request.code,
                "redirect_uri": request.redirect_uri,
                "client_id": settings.twitter_client_id,
                "code_verifier": request.code_verifier,
            },
            auth=(settings.twitter_client_id, settings.twitter_client_secret),
        )
        if token_response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Failed to exchange Twitter auth code",
            )
        tokens = token_response.json()

        userinfo_response = await client.get(
            config["userinfo_endpoint"],
            headers={"Authorization": f"Bearer {tokens['access_token']}"},
        )
        if userinfo_response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Failed to get Twitter user info",
            )
        userinfo = userinfo_response.json()

    user_data = userinfo.get("data", {})
    return {
        "uid": f"twitter:{user_data.get('id', '')}",
        "email": "",  # Twitter API v2 doesn't return email by default
        "display_name": user_data.get("name", ""),
    }
