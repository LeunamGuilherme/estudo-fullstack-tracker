"""api/services/decks.py — bizuário e entrevistas (mesmo motor, 2 arquivos)."""

from api import deps
from api.deps import CARDS_FILES


class DeckError(Exception):
    def __init__(self, status: int, detail: str):
        self.status = status
        self.detail = detail


def _cards_file(deck: str):
    if deck not in CARDS_FILES:
        raise DeckError(404, "deck não encontrado")
    return CARDS_FILES[deck]


def list_decks(deck: str) -> list:
    data = deps.carregar_cards(_cards_file(deck))
    return [
        {"id": t["id"], "nome": t["nome"], "total": len(t["bizus"])}
        for t in data["topicos"]
    ]


def get_deck(deck: str, topico_id: str) -> dict:
    data = deps.carregar_cards(_cards_file(deck))
    t = deps.topico(data, topico_id)
    if t is None:
        raise DeckError(404, "tópico não encontrado")
    return t


def create_deck(deck: str, nome: str) -> dict:
    nome = nome.strip()
    if not nome:
        raise DeckError(400, "nome vazio")
    tid = deps.slug(nome)
    if not tid:
        raise DeckError(400, "nome inválido")
    cards_file = _cards_file(deck)
    data = deps.carregar_cards(cards_file)
    if deps.topico(data, tid):
        raise DeckError(400, "tópico já existe")
    novo = {"id": tid, "nome": nome, "bizus": []}
    data["topicos"].append(novo)
    deps.salvar_cards(cards_file, data)
    return novo


def add_card(deck: str, topico_id: str, titulo: str, conteudo: str,
             board: str) -> dict:
    titulo, conteudo, board = titulo.strip(), conteudo.strip(), board.strip()
    if not titulo or (not conteudo and not board):
        raise DeckError(400, "título e conteúdo são obrigatórios")
    cards_file = _cards_file(deck)
    data = deps.carregar_cards(cards_file)
    t = deps.topico(data, topico_id)
    if t is None:
        raise DeckError(404, "tópico não encontrado")
    bizu = {
        "id": max((b["id"] for b in t["bizus"]), default=0) + 1,
        "titulo": titulo,
        "conteudo": conteudo,
    }
    if board:
        boards = deps.carregar_boards()
        if deps.board(boards, board) is None:
            raise DeckError(404, "quadro não encontrado")
        bizu["board"] = board
    t["bizus"].append(bizu)
    deps.salvar_cards(cards_file, data)
    return bizu


def delete_card(deck: str, topico_id: str, bizu_id: int) -> None:
    cards_file = _cards_file(deck)
    data = deps.carregar_cards(cards_file)
    t = deps.topico(data, topico_id)
    if t is None:
        raise DeckError(404, "tópico não encontrado")
    antes = len(t["bizus"])
    t["bizus"] = [b for b in t["bizus"] if b["id"] != bizu_id]
    if len(t["bizus"]) == antes:
        raise DeckError(404, "bizu não encontrado")
    deps.salvar_cards(cards_file, data)
