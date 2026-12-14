"""api/services/boards.py — quadros do whiteboard (elements + frames)."""

from api import db, deps


class BoardError(Exception):
    def __init__(self, status: int, detail: str):
        self.status = status
        self.detail = detail


def list_boards() -> list:
    return db.list_boards(deps.con)


def get_board(board_id: str) -> dict:
    b = db.get_board(deps.con, board_id)
    if b is None:
        raise BoardError(404, "quadro não encontrado")
    return b


def create_board(nome: str) -> dict:
    nome = nome.strip()
    if not nome:
        raise BoardError(400, "nome vazio")
    bid = deps.slug(nome)
    if not bid:
        raise BoardError(400, "nome inválido")
    if db.board_exists(deps.con, bid):
        total = len(db.list_boards(deps.con))
        bid = f"{bid}-{max(total, 1) + 1}"
    return db.insert_board(deps.con, {"id": bid, "nome": nome, "elements": []})


def save_board(board_id: str, elements: list,
               frames: list | None = None) -> int:
    if not db.board_exists(deps.con, board_id):
        raise BoardError(404, "quadro não encontrado")
    return db.save_board(deps.con, board_id, elements, frames)


def delete_board(board_id: str) -> None:
    if not db.board_exists(deps.con, board_id):
        raise BoardError(404, "quadro não encontrado")
    db.delete_board(deps.con, board_id)
