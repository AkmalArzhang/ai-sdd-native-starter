from datetime import UTC, datetime
from typing import ClassVar, Literal

from beanie import Document
from pydantic import Field
from pymongo import IndexModel


class User(Document):
    clerk_id: str
    email: str | None = None
    name: str | None = None
    image_url: str | None = None
    role: Literal["member", "admin"] = "member"
    clerk_updated_at: int = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    class Settings:
        name = "users"
        indexes: ClassVar[list[IndexModel]] = [
            IndexModel("clerk_id", unique=True, name="users_clerk_id")
        ]
