"""api/services/decks.py — bizuário e entrevistas (mesmo motor, 2 decks)."""

from api import db, deps

DECKS = {"bizus", "entrevistas"}


class DeckError(Exception):
    def __init__(self, status: int, detail: str):
        self.status = status
        self.detail = detail


def _check(deck: str) -> None:
    if deck not in DECKS:
        raise DeckError(404, "deck não encontrado")


def list_decks(deck: str) -> list:
    _check(deck)
    return db.list_deck_topics(deps.con, deck)


def get_deck(deck: str, topico_id: str) -> dict:
    _check(deck)
    t = db.get_deck_topic(deps.con, deck, topico_id)
    if t is None:
        raise DeckError(404, "tópico não encontrado")
    return t


def create_deck(deck: str, nome: str) -> dict:
    _check(deck)
    nome = nome.strip()
    if not nome:
        raise DeckError(400, "nome vazio")
    tid = deps.slug(nome)
    if not tid:
        raise DeckError(400, "nome inválido")
    if db.deck_topic_exists(deps.con, deck, tid):
        raise DeckError(400, "tópico já existe")
    return db.create_deck_topic(deps.con, deck, tid, nome)


def add_card(deck: str, topico_id: str, titulo: str, conteudo: str,
             board: str) -> dict:
    _check(deck)
    titulo, conteudo, board = titulo.strip(), conteudo.strip(), board.strip()
    if not titulo or (not conteudo and not board):
        raise DeckError(400, "título e conteúdo são obrigatórios")
    if not db.deck_topic_exists(deps.con, deck, topico_id):
        raise DeckError(404, "tópico não encontrado")
    bizu = {
        "id": db.next_card_id(deps.con, deck, topico_id),
        "titulo": titulo,
        "conteudo": conteudo,
    }
    if board:
        if not db.board_exists(deps.con, board):
            raise DeckError(404, "quadro não encontrado")
        bizu["board"] = board
    return db.insert_card(deps.con, deck, topico_id, bizu)


def delete_card(deck: str, topico_id: str, bizu_id: int) -> None:
    _check(deck)
    if not db.deck_topic_exists(deps.con, deck, topico_id):
        raise DeckError(404, "tópico não encontrado")
    if not db.delete_card(deps.con, deck, topico_id, bizu_id):
        raise DeckError(404, "bizu não encontrado")
