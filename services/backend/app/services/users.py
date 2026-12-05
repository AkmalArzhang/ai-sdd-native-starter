from datetime import UTC, datetime

from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from app.clients.clerk import ClerkProfile, fetch_profile
from app.config import Settings
from app.models.user import User
from app.schemas.user import UserProfile


async def upsert_profile(profile: ClerkProfile) -> User:
    collection = User.get_pymongo_collection()
    now = datetime.now(UTC)
    fields = {
        "email": next(
            (
                item.email_address
                for item in profile.email_addresses
                if item.id == profile.primary_email_address_id
            ),
            None,
        ),
        "name": " ".join(filter(None, (profile.first_name, profile.last_name))) or None,
        "image_url": profile.image_url,
        "clerk_updated_at": profile.updated_at,
        "updated_at": now,
    }
    identity = {"clerk_id": profile.id}
    try:
        await collection.update_one(
            identity,
            {"$setOnInsert": {**fields, "role": "member", "created_at": now}},
            upsert=True,
        )
    except DuplicateKeyError:
        # Lazy provisioning and the webhook can race on first sign-in.
        existing = await collection.find_one(identity, {"_id": 1})
        if existing is None:
            raise

    record = await collection.find_one_and_update(
        {**identity, "clerk_updated_at": {"$lt": profile.updated_at}},
        {"$set": fields},
        return_document=ReturnDocument.AFTER,
    )
    if record is None:
        record = await collection.find_one(identity)
    if record is None:
        raise RuntimeError("Clerk profile disappeared during provisioning.")
    return User.model_validate(record)


async def get_or_provision_user(clerk_id: str, settings: Settings) -> User:
    user = await User.find_one({"clerk_id": clerk_id})
    if user is not None:
        return user
    return await upsert_profile(await fetch_profile(clerk_id, settings))


def to_profile(user: User) -> UserProfile:
    return UserProfile(
        id=str(user.id),
        email=user.email,
        name=user.name,
        image_url=user.image_url,
        role=user.role,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )
