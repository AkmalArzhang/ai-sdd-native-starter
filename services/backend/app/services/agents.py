import asyncio
import logging
from time import perf_counter

from pydantic_ai.exceptions import AgentRunError
from pydantic_ai.models import Model
from pydantic_ai.usage import UsageLimits

from app.agents.assistant import assistant
from app.exceptions import AppError
from app.models.agent import AgentRun
from app.models.note import Note
from app.schemas.agent import AgentResult

logger = logging.getLogger(__name__)


async def summarize_note(note: Note, model: Model, timeout_seconds: float) -> AgentResult:
    if note.id is None:
        raise RuntimeError("Stored note has no MongoDB ID.")
    started = perf_counter()
    try:
        async with asyncio.timeout(timeout_seconds):
            result = await assistant.run(
                f"Title: {note.title}\n\nNote:\n{note.body}",
                model=model,
                usage_limits=UsageLimits(request_limit=4, total_tokens_limit=16000),
                model_settings={"max_tokens": 1200},
            )
    except TimeoutError as exc:
        logger.warning("agent_timeout model=%s", model.model_name)
        raise AppError(504, "model_timeout", "The model took too long to respond.") from exc
    except AgentRunError as exc:
        logger.warning("agent_failure model=%s type=%s", model.model_name, type(exc).__name__)
        raise AppError(502, "model_failed", "The model could not summarize the note.") from exc

    elapsed_ms = round((perf_counter() - started) * 1000)
    usage = result.usage
    run = await AgentRun(
        owner_id=note.owner_id,
        note_id=note.id,
        model=model.model_name,
        input_tokens=usage.input_tokens,
        output_tokens=usage.output_tokens,
        duration_ms=elapsed_ms,
    ).insert()
    return AgentResult(
        run_id=str(run.id),
        output=result.output,
        model=run.model,
        input_tokens=run.input_tokens,
        output_tokens=run.output_tokens,
        duration_ms=run.duration_ms,
    )
