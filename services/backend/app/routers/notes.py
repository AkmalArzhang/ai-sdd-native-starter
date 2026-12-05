from datetime import UTC, datetime
from typing import Annotated

from beanie import PydanticObjectId
from fastapi import APIRouter, Query, Response
from pymongo import ReturnDocument

from app.dependencies import CurrentUser
from app.exceptions import AUTH_ERROR, NOT_FOUND
from app.models.note import Note
from app.schemas.note import NoteInput, NotePage, NoteView
from app.services.notes import (
    get_owned_note,
    note_not_found,
    owned_note_filter,
    owner_id,
    to_note_view,
)

router = APIRouter(prefix="/notes", tags=["notes"], responses=AUTH_ERROR)


@router.get("", operation_id="listNotes")
async def list_notes(
    user: CurrentUser,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    cursor: PydanticObjectId | None = None,
) -> NotePage:
    """List the current user's notes, newest first, using cursor pagination."""
    query = Note.find({"owner_id": owner_id(user)})
    if cursor is not None:
        query = query.find({"_id": {"$lt": cursor}})
    notes = await query.sort("-_id").limit(limit + 1).to_list()
    return NotePage(
        items=[to_note_view(note) for note in notes[:limit]],
        next_cursor=str(notes[limit - 1].id) if len(notes) > limit else None,
    )


@router.post("", status_code=201, operation_id="createNote")
async def create_note(data: NoteInput, user: CurrentUser) -> NoteView:
    """Create a private note."""
    note = await Note(owner_id=owner_id(user), title=data.title, body=data.body).insert()
    return to_note_view(note)


@router.get("/{note_id}", operation_id="getNote", responses=NOT_FOUND)
async def get_note(note_id: PydanticObjectId, user: CurrentUser) -> NoteView:
    """Read a private note."""
    return to_note_view(await get_owned_note(user, note_id))


@router.put("/{note_id}", operation_id="updateNote", responses=NOT_FOUND)
async def update_note(note_id: PydanticObjectId, data: NoteInput, user: CurrentUser) -> NoteView:
    """Replace a note's title and body."""
    record = await Note.get_pymongo_collection().find_one_and_update(
        owned_note_filter(user, note_id),
        {"$set": {**data.model_dump(), "updated_at": datetime.now(UTC)}},
        return_document=ReturnDocument.AFTER,
    )
    if record is None:
        raise note_not_found()
    return to_note_view(Note.model_validate(record))


@router.delete("/{note_id}", status_code=204, operation_id="deleteNote", responses=NOT_FOUND)
async def delete_note(note_id: PydanticObjectId, user: CurrentUser) -> Response:
    """Delete a private note."""
    result = await Note.get_pymongo_collection().delete_one(owned_note_filter(user, note_id))
    if result.deleted_count == 0:
        raise note_not_found()
    return Response(status_code=204)
