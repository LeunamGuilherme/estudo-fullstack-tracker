"""api/deps.py — caminhos, storage e helpers de arquivos JSON.

Compartilhado por todos os services. Os dados continuam nos mesmos
arquivos do server.py antigo — nenhum dado é perdido na migração.
"""

import json
import re
import unicodedata
from pathlib import Path

from tracker.storage import JsonStorage

BASE = Path(__file__).resolve().parent.parent
DATA_DIR = BASE / "data"
INDEX = BASE / "web" / "index.html"

BIZUS = DATA_DIR / "bizus.json"
ENTREVISTAS = DATA_DIR / "entrevistas.json"
BOARDS = DATA_DIR / "boards.json"
CARDS_FILES = {"bizus": BIZUS, "entrevistas": ENTREVISTAS}

storage = JsonStorage(DATA_DIR)


def carregar_cards(path: Path) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"topicos": []}


def salvar_cards(path: Path, data: dict) -> None:
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def topico(data: dict, topico_id: str) -> dict | None:
    return next((t for t in data["topicos"] if t["id"] == topico_id), None)


def carregar_boards() -> dict:
    if BOARDS.exists():
        return json.loads(BOARDS.read_text(encoding="utf-8"))
    return {"boards": []}


def salvar_boards(data: dict) -> None:
    BOARDS.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def board(data: dict, board_id: str) -> dict | None:
    return next((b for b in data["boards"] if b["id"] == board_id), None)


def slug(texto: str) -> str:
    t = unicodedata.normalize("NFKD", texto)
    t = t.encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
