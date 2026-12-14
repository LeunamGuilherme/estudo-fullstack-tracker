"""api/services/boards.py — quadros do whiteboard (elements + frames)."""

from api import deps


class BoardError(Exception):
    def __init__(self, status: int, detail: str):
        self.status = status
        self.detail = detail


def list_boards() -> list:
    data = deps.carregar_boards()
    return [
        {
            "id": b["id"],
            "nome": b["nome"],
            "total": len(b.get("elements", [])),
            "frames": len(b.get("frames", [])),
        }
        for b in data["boards"]
    ]


def get_board(board_id: str) -> dict:
    data = deps.carregar_boards()
    b = deps.board(data, board_id)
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
    data = deps.carregar_boards()
    if deps.board(data, bid):
        bid = f"{bid}-{max(len(data['boards']), 1) + 1}"
    novo = {"id": bid, "nome": nome, "elements": []}
    data["boards"].append(novo)
    deps.salvar_boards(data)
    return novo


def save_board(board_id: str, elements: list,
               frames: list | None = None) -> int:
    data = deps.carregar_boards()
    b = deps.board(data, board_id)
    if b is None:
        raise BoardError(404, "quadro não encontrado")
    b["elements"] = elements
    if frames is not None:
        b["frames"] = frames
    deps.salvar_boards(data)
    return len(elements)


def delete_board(board_id: str) -> None:
    data = deps.carregar_boards()
    if deps.board(data, board_id) is None:
        raise BoardError(404, "quadro não encontrado")
    data["boards"] = [b for b in data["boards"] if b["id"] != board_id]
    deps.salvar_boards(data)
