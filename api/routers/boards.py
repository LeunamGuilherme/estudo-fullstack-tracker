"""api/routers/boards.py — /api/boards/* (whiteboard + IA Show)."""

from fastapi import APIRouter

from api.schemas import BoardIn, BoardSaveIn
from api.services import boards

router = APIRouter(prefix="/api/boards", tags=["boards"])


@router.get("")
def list_boards():
    return boards.list_boards()


@router.post("")
def create_board(body: BoardIn):
    return boards.create_board(body.nome)


@router.get("/{board_id}")
def get_board(board_id: str):
    return boards.get_board(board_id)


@router.post("/{board_id}/save")
def save_board(board_id: str, body: BoardSaveIn):
    total = boards.save_board(board_id, body.elements, body.frames)
    return {"ok": True, "total": total}


@router.post("/{board_id}/delete")
def delete_board(board_id: str):
    boards.delete_board(board_id)
    return {"ok": True}
