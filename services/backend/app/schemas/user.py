from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class UserProfile(BaseModel):
    id: str
    email: str | None
    name: str | None
    image_url: str | None
    role: Literal["member", "admin"]
    created_at: datetime
    updated_at: datetime
