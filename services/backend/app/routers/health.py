from fastapi import APIRouter

from app.dependencies import Database
from app.schemas.common import Health

router = APIRouter(tags=["health"])


@router.get("/health", operation_id="getHealth")
async def health() -> Health:
    """Report whether the API process can serve requests."""
    return Health()


@router.get("/ready", operation_id="getReadiness")
async def ready(database: Database) -> Health:
    """Report whether the API can reach MongoDB."""
    await database.command("ping")
    return Health()
