"""FastAPI dependency injection for services and repositories."""

from functools import lru_cache

from google.cloud import firestore

from app.repositories.firestore_user_repository import FirestoreUserRepository
from app.repositories.user_repository import UserRepository
from app.services.user_service import UserService


@lru_cache
def _get_firestore_client() -> firestore.AsyncClient:
    return firestore.AsyncClient()


def get_user_repository() -> UserRepository:
    db = _get_firestore_client()
    return FirestoreUserRepository(db)


def get_user_service() -> UserService:
    repo = get_user_repository()
    return UserService(repo)
