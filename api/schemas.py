"""api/schemas.py — contratos de entrada (o que o front manda no body)."""

from datetime import date

from pydantic import BaseModel, Field, field_validator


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
    minutes: int = Field(gt=0)
    note: str = Field(default="", max_length=500)
    topic_id: int | None = Field(default=None, ge=1)


class NoteIn(BaseModel):
    text: str
    topic_id: int | None = None


class DayIn(BaseModel):
    day: str = ""

    @field_validator("day")
    @classmethod
    def data_valida(cls, v: str) -> str:
        if v.strip():
            try:
                date.fromisoformat(v.strip())
            except ValueError:
                raise ValueError("data inválida — use yyyy-mm-dd")
        return v


# ---------- modelos de SAÍDA (response_model) ----------
# Declaram o formato da resposta: documentam no /docs e FILTRAM
# campos — se o service devolver algo a mais, não vaza.


class DeckOut(BaseModel):
    id: str
    nome: str
    total: int


class BoardOut(BaseModel):
    id: str
    nome: str
    total: int
    frames: int = 0


class MeOut(BaseModel):
    name: str
