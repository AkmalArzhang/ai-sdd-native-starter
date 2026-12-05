import asyncio
import logging
from typing import Literal

import httpx
from clerk_backend_api import Clerk
from clerk_backend_api.models import ClerkBaseError
from clerk_backend_api.security.authenticaterequest import authenticate_request_async
from clerk_backend_api.security.types import AuthenticateRequestOptions
from fastapi import Request
from pydantic import BaseModel, ValidationError
from svix.webhooks import Webhook, WebhookVerificationError

from app.config import Settings
from app.exceptions import AppError

logger = logging.getLogger(__name__)


class ClerkEmail(BaseModel):
    id: str
    email_address: str


class ClerkProfile(BaseModel):
    id: str
    primary_email_address_id: str | None = None
    email_addresses: list[ClerkEmail] = []
    first_name: str | None = None
    last_name: str | None = None
    image_url: str | None = None
    updated_at: int


class ClerkEvent(BaseModel):
    type: str


class ClerkProfileEvent(BaseModel):
    type: Literal["user.created", "user.updated"]
    data: ClerkProfile


async def session_subject(request: Request, settings: Settings) -> str:
    if not settings.clerk_secret_key:
        raise AppError(503, "auth_disabled", "Clerk is not configured.")
    try:
        async with asyncio.timeout(5):
            state = await authenticate_request_async(
                request,
                AuthenticateRequestOptions(
                    secret_key=settings.clerk_secret_key.get_secret_value(),
                    jwt_key=settings.clerk_jwt_key.get_secret_value()
                    if settings.clerk_jwt_key
                    else None,
                    authorized_parties=settings.clerk_authorized_parties,
                    accepts_token=["session_token"],
                ),
            )
    except (TimeoutError, httpx.RequestError) as exc:
        logger.warning("clerk_verification_unavailable type=%s", type(exc).__name__)
        raise AppError(503, "auth_unavailable", "Session verification is unavailable.") from exc
    claims = state.payload or {}
    subject = claims.get("sub")
    if (
        not state.is_signed_in
        or claims.get("iss") != settings.clerk_issuer
        or not isinstance(claims.get("exp"), int)
        or not isinstance(claims.get("sid"), str)
        or not isinstance(subject, str)
        or not subject
    ):
        raise AppError(401, "invalid_session", "A valid Clerk session is required.")
    return subject


async def fetch_profile(clerk_id: str, settings: Settings) -> ClerkProfile:
    if not settings.clerk_secret_key:
        raise AppError(503, "auth_disabled", "Clerk is not configured.")
    try:
        async with Clerk(bearer_auth=settings.clerk_secret_key.get_secret_value()) as clerk:
            record = await clerk.users.get_async(user_id=clerk_id, timeout_ms=4000)
        return ClerkProfile.model_validate(record, from_attributes=True)
    except (ClerkBaseError, httpx.RequestError, ValidationError) as exc:
        logger.warning("clerk_profile_unavailable type=%s", type(exc).__name__)
        raise AppError(503, "profile_unavailable", "The Clerk profile is unavailable.") from exc


def verify_profile_event(
    data: bytes, headers: dict[str, str], settings: Settings
) -> ClerkProfileEvent | None:
    if not settings.clerk_webhook_signing_secret:
        raise AppError(503, "webhook_disabled", "Clerk webhooks are not configured.")
    try:
        Webhook(settings.clerk_webhook_signing_secret.get_secret_value()).verify(data, headers)
    except (WebhookVerificationError, ValueError) as exc:
        raise AppError(400, "invalid_signature", "Webhook signature is invalid.") from exc
    try:
        event = ClerkEvent.model_validate_json(data)
        if event.type in {"user.created", "user.updated"}:
            return ClerkProfileEvent.model_validate_json(data)
    except ValidationError as exc:
        raise AppError(400, "invalid_event", "Webhook payload is invalid.") from exc
    return None
