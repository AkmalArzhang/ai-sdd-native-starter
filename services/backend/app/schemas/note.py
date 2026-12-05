from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, StringConstraints

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Body = Annotated[str, StringConstraints(max_length=12000)]


class NoteInput(BaseModel):
    title: Title
    body: Body = ""


class NoteView(NoteInput):
    id: str
    created_at: datetime
    updated_at: datetime


class NotePage(BaseModel):
    items: list[NoteView]
    next_cursor: str | None
