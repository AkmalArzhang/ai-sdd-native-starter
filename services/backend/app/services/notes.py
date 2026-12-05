from beanie import PydanticObjectId

from app.exceptions import AppError
from app.models.note import Note
from app.models.user import User
from app.schemas.note import NoteView


def owner_id(user: User) -> PydanticObjectId:
    if user.id is None:
        raise RuntimeError("Authenticated user has no MongoDB ID.")
    return user.id


def owned_note_filter(user: User, note_id: PydanticObjectId) -> dict[str, PydanticObjectId]:
    return {"_id": note_id, "owner_id": owner_id(user)}


def note_not_found() -> AppError:
    return AppError(404, "note_not_found", "Note not found.")


async def get_owned_note(user: User, note_id: PydanticObjectId) -> Note:
    note = await Note.find_one(owned_note_filter(user, note_id))
    if note is None:
        raise note_not_found()
    return note


def to_note_view(note: Note) -> NoteView:
    return NoteView(
        id=str(note.id),
        title=note.title,
        body=note.body,
        created_at=note.created_at,
        updated_at=note.updated_at,
    )
