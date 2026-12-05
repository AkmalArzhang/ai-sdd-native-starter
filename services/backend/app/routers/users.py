from fastapi import APIRouter

from app.dependencies import CurrentUser
from app.exceptions import AUTH_ERROR
from app.schemas.user import UserProfile
from app.services.users import to_profile

router = APIRouter(prefix="/users", tags=["users"], responses=AUTH_ERROR)


@router.get("/me", operation_id="getCurrentUser")
async def me(user: CurrentUser) -> UserProfile:
    """Return the local application profile for the signed-in user."""
    return to_profile(user)
