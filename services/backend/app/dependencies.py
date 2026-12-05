from typing import Annotated, cast

from fastapi import Depends, Request, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pymongo.asynchronous.database import AsyncDatabase

from app.clients.clerk import session_subject
from app.config import Settings
from app.exceptions import AppError
from app.models.user import User
from app.services.users import get_or_provision_user

bearer = HTTPBearer(auto_error=False, scheme_name="ClerkSession", bearerFormat="JWT")


def get_settings(request: Request) -> Settings:
    return cast(Settings, request.app.state.settings)


def get_database(request: Request) -> AsyncDatabase[dict[str, object]]:
    return cast("AsyncDatabase[dict[str, object]]", request.app.state.database)


AppSettings = Annotated[Settings, Depends(get_settings)]
Database = Annotated[AsyncDatabase[dict[str, object]], Depends(get_database)]


async def current_user(
    request: Request,
    settings: AppSettings,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Security(bearer)],
) -> User:
    if credentials is None:
        raise AppError(401, "missing_session", "Sign in to continue.")
    return await get_or_provision_user(await session_subject(request, settings), settings)


CurrentUser = Annotated[User, Depends(current_user)]
