"""api/db.py — SQLite: schema, seed a partir dos JSONs, helpers de query.

O banco nasce migrando os arquivos de data/ (roadmap.json,
progress.json, bizus.json, entrevistas.json, boards.json) — se as
tabelas estiverem vazias, o seed roda sozinho no primeiro boot.
"""

import json
import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS topics (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    phase TEXT NOT NULL,
    items TEXT NOT NULL DEFAULT '[]',
    study_dates TEXT NOT NULL DEFAULT '[]'
);
CREATE TABLE IF NOT EXISTS sessions (
    date TEXT NOT NULL,
    minutes INTEGER NOT NULL,
    note TEXT,
    topic TEXT
);
CREATE TABLE IF NOT EXISTS journal (
    date TEXT NOT NULL,
    text TEXT NOT NULL,
    topic TEXT
);
CREATE TABLE IF NOT EXISTS deck_topics (
    deck TEXT NOT NULL,
    id TEXT NOT NULL,
    nome TEXT NOT NULL,
    ordem INTEGER NOT NULL,
    PRIMARY KEY (deck, id)
);
CREATE TABLE IF NOT EXISTS cards (
    deck TEXT NOT NULL,
    topico_id TEXT NOT NULL,
    id INTEGER NOT NULL,
    titulo TEXT NOT NULL,
    conteudo TEXT NOT NULL DEFAULT '',
    board TEXT,
    ordem INTEGER NOT NULL,
    PRIMARY KEY (deck, topico_id, id)
);
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    name TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS boards (
    id TEXT PRIMARY KEY,
    nome TEXT NOT NULL,
    elements TEXT NOT NULL DEFAULT '[]',
    frames TEXT
);
"""


def _load_json(path: Path, default):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return default


def _seed(con: sqlite3.Connection, data_dir: Path) -> None:
    """Migra os JSONs de data/ pras tabelas (roda uma vez só)."""
    roadmap = _load_json(data_dir / "roadmap.json", {"topics": []})
    con.executemany(
        "INSERT OR REPLACE INTO topics (id, title, phase, items, study_dates)"
        " VALUES (?, ?, ?, ?, ?)",
        [
            (
                t["id"],
                t["title"],
                t["phase"],
                json.dumps(t.get("items", []), ensure_ascii=False),
                json.dumps(t.get("study_dates", [])),
            )
            for t in roadmap["topics"]
        ],
    )

    progress = _load_json(data_dir / "progress.json",
                          {"sessions": [], "journal": []})
    con.executemany(
        "INSERT INTO sessions (date, minutes, note, topic) VALUES (?, ?, ?, ?)",
        [
            (s["date"], s["minutes"], s.get("note"), s.get("topic"))
            for s in progress["sessions"]
        ],
    )
    con.executemany(
        "INSERT INTO journal (date, text, topic) VALUES (?, ?, ?)",
        [
            (e["date"], e["text"], e.get("topic"))
            for e in progress["journal"]
        ],
    )

    for deck in ("bizus", "entrevistas"):
        data = _load_json(data_dir / f"{deck}.json", {"topicos": []})
        for i, t in enumerate(data["topicos"]):
            con.execute(
                "INSERT OR REPLACE INTO deck_topics (deck, id, nome, ordem)"
                " VALUES (?, ?, ?, ?)",
                (deck, t["id"], t["nome"], i),
            )
            con.executemany(
                "INSERT OR REPLACE INTO cards"
                " (deck, topico_id, id, titulo, conteudo, board, ordem)"
                " VALUES (?, ?, ?, ?, ?, ?, ?)",
                [
                    (
                        deck, t["id"], b["id"], b["titulo"],
                        b.get("conteudo", ""), b.get("board"), j,
                    )
                    for j, b in enumerate(t["bizus"])
                ],
            )

    boards = _load_json(data_dir / "boards.json", {"boards": []})
    con.executemany(
        "INSERT OR REPLACE INTO boards (id, nome, elements, frames)"
        " VALUES (?, ?, ?, ?)",
        [
            (
                b["id"], b["nome"],
                json.dumps(b.get("elements", []), ensure_ascii=False),
                json.dumps(b["frames"], ensure_ascii=False)
                if "frames" in b else None,
            )
            for b in boards["boards"]
        ],
    )
    con.commit()


def init(db_path, data_dir) -> sqlite3.Connection:
    """Cria as tabelas e semeia a partir dos JSONs se estiver vazio."""
    con = sqlite3.connect(str(db_path), check_same_thread=False)
    con.executescript(SCHEMA)
    vazio = con.execute("SELECT COUNT(*) FROM topics").fetchone()[0] == 0
    if vazio:
        _seed(con, Path(data_dir))
    return con


# ---------- decks (bizus + entrevistas) ----------

def list_deck_topics(con, deck: str) -> list:
    rows = con.execute(
        "SELECT id, nome FROM deck_topics WHERE deck = ? ORDER BY ordem",
        (deck,),
    ).fetchall()
    return [
        {
            "id": r[0],
            "nome": r[1],
            "total": con.execute(
                "SELECT COUNT(*) FROM cards WHERE deck = ? AND topico_id = ?",
                (deck, r[0]),
            ).fetchone()[0],
        }
        for r in rows
    ]


def get_deck_topic(con, deck: str, topico_id: str) -> dict | None:
    row = con.execute(
        "SELECT nome FROM deck_topics WHERE deck = ? AND id = ?",
        (deck, topico_id),
    ).fetchone()
    if row is None:
        return None
    cards = con.execute(
        "SELECT id, titulo, conteudo, board FROM cards"
        " WHERE deck = ? AND topico_id = ? ORDER BY ordem",
        (deck, topico_id),
    ).fetchall()
    return {
        "id": topico_id,
        "nome": row[0],
        "bizus": [
            {
                "id": c[0],
                "titulo": c[1],
                "conteudo": c[2],
                **({"board": c[3]} if c[3] else {}),
            }
            for c in cards
        ],
    }


def create_deck_topic(con, deck: str, tid: str, nome: str) -> dict:
    ordem = con.execute(
        "SELECT COALESCE(MAX(ordem) + 1, 0) FROM deck_topics WHERE deck = ?",
        (deck,),
    ).fetchone()[0]
    con.execute(
        "INSERT INTO deck_topics (deck, id, nome, ordem) VALUES (?, ?, ?, ?)",
        (deck, tid, nome, ordem),
    )
    con.commit()
    return {"id": tid, "nome": nome, "bizus": []}


def deck_topic_exists(con, deck: str, tid: str) -> bool:
    return con.execute(
        "SELECT 1 FROM deck_topics WHERE deck = ? AND id = ?",
        (deck, tid),
    ).fetchone() is not None


def next_card_id(con, deck: str, topico_id: str) -> int:
    return con.execute(
        "SELECT COALESCE(MAX(id) + 1, 1) FROM cards"
        " WHERE deck = ? AND topico_id = ?",
        (deck, topico_id),
    ).fetchone()[0]


def insert_card(con, deck: str, topico_id: str, bizu: dict) -> dict:
    ordem = con.execute(
        "SELECT COALESCE(MAX(ordem) + 1, 0) FROM cards"
        " WHERE deck = ? AND topico_id = ?",
        (deck, topico_id),
    ).fetchone()[0]
    con.execute(
        "INSERT INTO cards (deck, topico_id, id, titulo, conteudo, board, ordem)"
        " VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            deck, topico_id, bizu["id"], bizu["titulo"],
            bizu.get("conteudo", ""), bizu.get("board"), ordem,
        ),
    )
    con.commit()
    return bizu


def delete_card(con, deck: str, topico_id: str, bizu_id: int) -> bool:
    cur = con.execute(
        "DELETE FROM cards WHERE deck = ? AND topico_id = ? AND id = ?",
        (deck, topico_id, bizu_id),
    )
    con.commit()
    return cur.rowcount > 0


def cards_stats(con, deck: str) -> tuple[int, int]:
    total = con.execute(
        "SELECT COUNT(*) FROM cards WHERE deck = ?", (deck,)
    ).fetchone()[0]
    topicos = con.execute(
        "SELECT COUNT(*) FROM deck_topics WHERE deck = ?", (deck,)
    ).fetchone()[0]
    return total, topicos


# ---------- boards ----------

def list_boards(con) -> list:
    rows = con.execute(
        "SELECT id, nome, elements, frames FROM boards ORDER BY rowid"
    ).fetchall()
    return [
        {
            "id": r[0],
            "nome": r[1],
            "total": len(json.loads(r[2])),
            "frames": len(json.loads(r[3])) if r[3] else 0,
        }
        for r in rows
    ]


def get_board(con, board_id: str) -> dict | None:
    row = con.execute(
        "SELECT nome, elements, frames FROM boards WHERE id = ?",
        (board_id,),
    ).fetchone()
    if row is None:
        return None
    board = {"id": board_id, "nome": row[0], "elements": json.loads(row[1])}
    if row[2]:
        board["frames"] = json.loads(row[2])
    return board


def board_exists(con, board_id: str) -> bool:
    return con.execute(
        "SELECT 1 FROM boards WHERE id = ?", (board_id,)
    ).fetchone() is not None


def insert_board(con, board: dict) -> dict:
    con.execute(
        "INSERT INTO boards (id, nome, elements) VALUES (?, ?, ?)",
        (board["id"], board["nome"], json.dumps([], ensure_ascii=False)),
    )
    con.commit()
    return board


def save_board(con, board_id: str, elements: list,
               frames: list | None) -> int:
    con.execute(
        "UPDATE boards SET elements = ? WHERE id = ?",
        (json.dumps(elements, ensure_ascii=False), board_id),
    )
    if frames is not None:
        con.execute(
            "UPDATE boards SET frames = ? WHERE id = ?",
            (json.dumps(frames, ensure_ascii=False), board_id),
        )
    con.commit()
    return len(elements)


def delete_board(con, board_id: str) -> None:
    con.execute("DELETE FROM boards WHERE id = ?", (board_id,))
    con.commit()
