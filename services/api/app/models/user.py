from datetime import datetime

from pydantic import BaseModel, Field


class UserBase(BaseModel):
    display_name: str
    email: str
    auth_provider: str
    region: str = "eu-west-1"


class UserCreate(UserBase):
    uid: str


class User(UserBase):
    uid: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    profile_complete: bool = False
    verified: bool = False


class UserProfile(BaseModel):
    bio: str = Field(default="", max_length=500)
    date_of_birth: str | None = None
    gender: str | None = None
    interested_in: list[str] = Field(default_factory=list)
    interests: list[str] = Field(default_factory=list, max_length=20)
    photos: list[dict] = Field(default_factory=list)
