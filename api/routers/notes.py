"""api/routers/notes.py — /api/session e /api/note (registros gerais)."""

from fastapi import APIRouter, HTTPException, Depends

from api.schemas import NoteIn, SessionIn
from api.services import notes

router = APIRouter(prefix="/api", tags=["notes"])

from api.routers.auth import get_current_user
DEPS = [Depends(get_current_user)]


@router.post("/session", dependencies=DEPS)
def add_session(body: SessionIn):
    if body.minutes <= 0:
        raise HTTPException(
            status_code=400,
            detail="informe os minutos estudados (maior que zero)",
        )
    return notes.add_session(body.minutes, body.note, body.topic_id)


@router.post("/note", dependencies=DEPS)
def add_note(body: NoteIn):
    if not body.text.strip():
        raise HTTPException(status_code=400, detail="anotação vazia")
    return notes.add_note(body.text, body.topic_id)
