from abc import ABC, abstractmethod

from app.models.user import User, UserCreate, UserProfile


class UserRepository(ABC):
    """Abstract repository for user data access.

    Implement this interface to swap the underlying database
    (e.g., Firestore → PostgreSQL) without changing business logic.
    """

    @abstractmethod
    async def create_user(self, user: UserCreate) -> User:
        ...

    @abstractmethod
    async def get_user(self, uid: str) -> User | None:
        ...

    @abstractmethod
    async def update_user(self, uid: str, data: dict) -> User:
        ...

    @abstractmethod
    async def delete_user(self, uid: str) -> None:
        ...

    @abstractmethod
    async def get_profile(self, uid: str) -> UserProfile | None:
        ...

    @abstractmethod
    async def update_profile(self, uid: str, profile: UserProfile) -> UserProfile:
        ...
