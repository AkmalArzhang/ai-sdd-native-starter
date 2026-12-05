from typing import cast

from beanie import PydanticObjectId
from fastapi import APIRouter, Request
from pydantic_ai.models import Model

from app.dependencies import AppSettings, CurrentUser
from app.exceptions import AUTH_ERROR, NOT_FOUND, AppError
from app.schemas.agent import AgentResult
from app.schemas.common import ErrorResponse
from app.services.agents import summarize_note
from app.services.notes import get_owned_note

router = APIRouter(prefix="/agents", tags=["agents"], responses=AUTH_ERROR)


@router.post(
    "/notes/{note_id}/summary",
    operation_id="summarizeNote",
    responses={
        **NOT_FOUND,
        502: {"model": ErrorResponse, "description": "Model failed"},
        504: {"model": ErrorResponse, "description": "Model timed out"},
    },
)
async def summarize(
    note_id: PydanticObjectId, user: CurrentUser, settings: AppSettings, request: Request
) -> AgentResult:
    """Generate a structured summary of an owned note and save usage metadata."""
    note = await get_owned_note(user, note_id)
    model = cast(Model | None, request.app.state.ai_model)
    if model is None:
        raise AppError(503, "agent_disabled", "Configure an AI model to summarize notes.")
    return await summarize_note(note, model, settings.ai_timeout_seconds)
