from datetime import datetime

from google.cloud import firestore

from app.models.user import User, UserCreate, UserProfile
from app.repositories.user_repository import UserRepository


class FirestoreUserRepository(UserRepository):
    def __init__(self, db: firestore.AsyncClient):
        self._db = db
        self._collection = "users"

    async def create_user(self, user: UserCreate) -> User:
        now = datetime.utcnow()
        user_data = User(
            **user.model_dump(),
            created_at=now,
            updated_at=now,
        )
        doc_ref = self._db.collection(self._collection).document(user.uid)
        await doc_ref.set(user_data.model_dump())
        return user_data

    async def get_user(self, uid: str) -> User | None:
        doc_ref = self._db.collection(self._collection).document(uid)
        doc = await doc_ref.get()
        if not doc.exists:
            return None
        return User(**doc.to_dict())

    async def update_user(self, uid: str, data: dict) -> User:
        data["updated_at"] = datetime.utcnow()
        doc_ref = self._db.collection(self._collection).document(uid)
        await doc_ref.update(data)
        updated = await doc_ref.get()
        return User(**updated.to_dict())

    async def delete_user(self, uid: str) -> None:
        doc_ref = self._db.collection(self._collection).document(uid)
        await doc_ref.delete()

    async def get_profile(self, uid: str) -> UserProfile | None:
        doc_ref = (
            self._db.collection(self._collection)
            .document(uid)
            .collection("profile")
            .document("data")
        )
        doc = await doc_ref.get()
        if not doc.exists:
            return None
        return UserProfile(**doc.to_dict())

    async def update_profile(self, uid: str, profile: UserProfile) -> UserProfile:
        doc_ref = (
            self._db.collection(self._collection)
            .document(uid)
            .collection("profile")
            .document("data")
        )
        await doc_ref.set(profile.model_dump(), merge=True)
        return profile
