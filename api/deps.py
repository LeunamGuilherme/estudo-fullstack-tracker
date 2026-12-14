"""api/deps.py — caminhos, conexão e storage compartilhados.

`init()` cria o schema e semeia a partir dos JSONs se o banco
estiver vazio (migração automática no primeiro boot).
"""

import re
import unicodedata
from pathlib import Path

from api import db as _db
from tracker.storage import SqliteStorage

BASE = Path(__file__).resolve().parent.parent
DATA_DIR = BASE / "data"
INDEX = BASE / "web" / "index.html"
DB_PATH = DATA_DIR / "tracker.db"

con: "object" = None
storage = None


def init(db_path=DB_PATH, data_dir=DATA_DIR):
    """Liga a camada de dados. Chamado no import e pelos testes."""
    global con, storage
    con = _db.init(db_path, data_dir)
    storage = SqliteStorage(con)


init()


def slug(texto: str) -> str:
    t = unicodedata.normalize("NFKD", texto)
    t = t.encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
