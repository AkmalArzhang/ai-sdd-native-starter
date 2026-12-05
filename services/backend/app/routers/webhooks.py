from fastapi import APIRouter, Request, Response

from app.clients.clerk import verify_profile_event
from app.dependencies import AppSettings
from app.exceptions import AppError
from app.schemas.common import ErrorResponse
from app.services.users import upsert_profile

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post(
    "/clerk",
    status_code=204,
    operation_id="receiveClerkWebhook",
    responses={
        400: {"model": ErrorResponse, "description": "Invalid event or signature"},
        413: {"model": ErrorResponse, "description": "Payload too large"},
    },
)
async def clerk_webhook(request: Request, settings: AppSettings) -> Response:
    """Verify and apply Clerk profile creation and update events."""
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > 256 * 1024:
            raise AppError(413, "payload_too_large", "Webhook payload is too large.")
        body.extend(chunk)
    event = verify_profile_event(bytes(body), dict(request.headers), settings)
    if event is not None:
        await upsert_profile(event.data)
    return Response(status_code=204)
