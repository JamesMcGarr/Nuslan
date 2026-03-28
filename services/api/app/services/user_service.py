from datetime import datetime

from app.models.user import User, UserCreate
from app.repositories.user_repository import UserRepository


class UserService:
    """Handles user business logic — creation, retrieval, sync on login."""

    def __init__(self, repo: UserRepository):
        self._repo = repo

    async def get_or_create_user(
        self,
        uid: str,
        email: str,
        display_name: str,
        auth_provider: str,
        region: str = "eu-west-1",
    ) -> User:
        """Find existing user or create a new one on first login."""
        existing = await self._repo.get_user(uid)
        if existing:
            # Update last login timestamp
            return await self._repo.update_user(uid, {"updated_at": datetime.utcnow()})

        return await self._repo.create_user(
            UserCreate(
                uid=uid,
                display_name=display_name,
                email=email,
                auth_provider=auth_provider,
                region=region,
            )
        )

    async def get_user(self, uid: str) -> User | None:
        return await self._repo.get_user(uid)

    async def delete_user(self, uid: str) -> None:
        return await self._repo.delete_user(uid)

    async def export_user_data(self, uid: str) -> dict | None:
        """Export all user data for GDPR compliance."""
        user = await self._repo.get_user(uid)
        if not user:
            return None

        profile = await self._repo.get_profile(uid)
        data = {"user": user.model_dump()}
        if profile:
            data["profile"] = profile.model_dump()
        return data
