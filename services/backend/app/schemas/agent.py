from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

SummaryText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=700)]


class NoteSummary(BaseModel):
    summary: SummaryText
    themes: list[SummaryText] = Field(max_length=5)


class AgentResult(BaseModel):
    run_id: str
    output: NoteSummary
    model: str
    input_tokens: int
    output_tokens: int
    duration_ms: int
