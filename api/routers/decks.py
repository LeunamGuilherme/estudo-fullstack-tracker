"""api/routers/decks.py — /api/bizus/* e /api/entrevistas/* (mesmo motor)."""

from fastapi import APIRouter, Depends

from api.schemas import CardIn, DeckIn, DeckOut
from api.services import decks

router = APIRouter(prefix="/api", tags=["decks"])

from api.routers.auth import get_current_user
DEPS = [Depends(get_current_user)]


@router.get("/{deck}", response_model=list[DeckOut])
def list_decks(deck: str):
    return decks.list_decks(deck)


@router.post("/{deck}", status_code=200, dependencies=DEPS)
def create_deck(deck: str, body: DeckIn):
    return decks.create_deck(deck, body.nome)


@router.get("/{deck}/{topico_id}")
def get_deck(deck: str, topico_id: str):
    return decks.get_deck(deck, topico_id)


@router.post("/{deck}/{topico_id}/add", dependencies=DEPS)
def add_card(deck: str, topico_id: str, body: CardIn):
    return decks.add_card(
        deck, topico_id, body.titulo, body.conteudo, body.board
    )


@router.post("/{deck}/{topico_id}/delete/{bizu_id}", dependencies=DEPS)
def delete_card(deck: str, topico_id: str, bizu_id: int):
    decks.delete_card(deck, topico_id, bizu_id)
    return {"ok": True}
