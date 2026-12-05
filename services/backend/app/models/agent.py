from datetime import UTC, datetime
from typing import ClassVar

from beanie import Document, PydanticObjectId
from pydantic import Field
from pymongo import ASCENDING, DESCENDING, IndexModel


class AgentRun(Document):
    owner_id: PydanticObjectId
    note_id: PydanticObjectId
    model: str
    input_tokens: int
    output_tokens: int
    duration_ms: int
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    class Settings:
        name = "agent_runs"
        indexes: ClassVar[list[IndexModel]] = [
            IndexModel(
                [("owner_id", ASCENDING), ("created_at", DESCENDING)], name="agent_runs_owner"
            )
        ]
