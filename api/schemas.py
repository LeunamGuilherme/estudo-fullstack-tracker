"""api/schemas.py — contratos de entrada (o que o front manda no body)."""

from pydantic import BaseModel


class DeckIn(BaseModel):
    nome: str


class CardIn(BaseModel):
    titulo: str
    conteudo: str = ""
    board: str = ""


class BoardIn(BaseModel):
    nome: str


class BoardSaveIn(BaseModel):
    elements: list
    frames: list | None = None


class SessionIn(BaseModel):
    minutes: int
    note: str = ""
    topic_id: int | None = None


class NoteIn(BaseModel):
    text: str
    topic_id: int | None = None


class DayIn(BaseModel):
    day: str = ""
