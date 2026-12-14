"""api/routers/boards.py — /api/boards/* (whiteboard + IA Show)."""

from fastapi import APIRouter, Depends

from api.schemas import BoardIn, BoardOut, BoardSaveIn
from api.services import boards

router = APIRouter(prefix="/api/boards", tags=["boards"])

from api.routers.auth import get_current_user
DEPS = [Depends(get_current_user)]


@router.get("", response_model=list[BoardOut])
def list_boards():
    return boards.list_boards()


@router.post("", dependencies=DEPS)
def create_board(body: BoardIn):
    return boards.create_board(body.nome)


@router.get("/{board_id}")
def get_board(board_id: str):
    return boards.get_board(board_id)


@router.post("/{board_id}/save", dependencies=DEPS)
def save_board(board_id: str, body: BoardSaveIn):
    total = boards.save_board(board_id, body.elements, body.frames)
    return {"ok": True, "total": total}


@router.post("/{board_id}/delete", dependencies=DEPS)
def delete_board(board_id: str):
    boards.delete_board(board_id)
    return {"ok": True}
