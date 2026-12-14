import json
import sqlite3
from abc import ABC, abstractmethod
from pathlib import Path

from .models import JournalEntry, Roadmap, StudySession, Topic, novo_item


def _topic_from(raw: dict) -> Topic:
    """Monta um Topic a partir do JSON.

    Formato novo: "items" já vem pronto (title/done/date).
    Formato antigo (lessons_done/lessons_total/lesson_dates): converte
    pra itens genéricos "Lição n" mantendo o progresso.
    """
    items = raw.get("items")
    if items:
        itens = [
            i if isinstance(i, dict) else novo_item(str(i))
            for i in items
        ]
        for i in itens:
            i.setdefault("done", False)
            i.setdefault("date", None)
    else:
        done = raw.get("lessons_done", 0)
        dates = raw.get("lesson_dates", [])
        itens = [
            novo_item(
                f"Lição {i + 1}",
                done=i < done,
                item_date=dates[i] if i < done and i < len(dates) else None,
            )
            for i in range(raw.get("lessons_total", 0))
        ]
    return Topic(id=raw["id"], title=raw["title"], phase=raw["phase"], items=itens,
                 study_dates=raw.get("study_dates", []))


class Storage(ABC):
    """Contrato de persistência.

    Quando você chegar na fase de banco de dados do roadmap, crie uma
    classe SqliteStorage(Storage) implementando estes mesmos métodos e
    troque no cli.py — o resto do código continua funcionando igual.
    """

    @abstractmethod
    def load_roadmap(self) -> Roadmap: ...

    @abstractmethod
    def save_roadmap(self, roadmap: Roadmap) -> None: ...

    @abstractmethod
    def load_sessions(self) -> list[StudySession]: ...

    @abstractmethod
    def add_session(self, session: StudySession) -> None: ...

    @abstractmethod
    def load_journal(self) -> list[JournalEntry]: ...

    @abstractmethod
    def add_journal_entry(self, entry: JournalEntry) -> None: ...


class JsonStorage(Storage):
    def __init__(self, data_dir: Path):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.roadmap_file = self.data_dir / "roadmap.json"
        self.data_file = self.data_dir / "progress.json"

    # --- roadmap ---
    def load_roadmap(self) -> Roadmap:
        raw = json.loads(self.roadmap_file.read_text(encoding="utf-8"))
        return Roadmap([_topic_from(t) for t in raw["topics"]])

    def save_roadmap(self, roadmap: Roadmap) -> None:
        raw = {
            "topics": [
                {
                    "id": t.id,
                    "title": t.title,
                    "phase": t.phase,
                    "items": t.items,
                    "study_dates": t.study_dates,
                }
                for t in roadmap.topics
            ]
        }
        self.roadmap_file.write_text(
            json.dumps(raw, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    # --- sessões e diário ---
    def _load_data(self) -> dict:
        if not self.data_file.exists():
            return {"sessions": [], "journal": []}
        return json.loads(self.data_file.read_text(encoding="utf-8"))

    def _save_data(self, data: dict) -> None:
        self.data_file.write_text(
            json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    def load_sessions(self) -> list[StudySession]:
        return [StudySession(**s) for s in self._load_data()["sessions"]]

    def add_session(self, session: StudySession) -> None:
        data = self._load_data()
        data["sessions"].append(vars(session))
        self._save_data(data)

    def load_journal(self) -> list[JournalEntry]:
        return [JournalEntry(**e) for e in self._load_data()["journal"]]

    def add_journal_entry(self, entry: JournalEntry) -> None:
        data = self._load_data()
        data["journal"].append(vars(entry))
        self._save_data(data)


class SqliteStorage(Storage):
    """Storage em SQLite — recebe a conexão já com schema criado.

    items e study_dates ficam como colunas JSON (trade-off consciente:
    são listas de valor único por módulo, nunca consultadas por partes).
    """

    def __init__(self, con: sqlite3.Connection):
        self.con = con

    # --- roadmap ---
    def load_roadmap(self) -> Roadmap:
        rows = self.con.execute(
            "SELECT id, title, phase, items, study_dates FROM topics ORDER BY id"
        ).fetchall()
        return Roadmap([
            Topic(
                id=r[0],
                title=r[1],
                phase=r[2],
                items=json.loads(r[3]),
                study_dates=json.loads(r[4]),
            )
            for r in rows
        ])

    def save_roadmap(self, roadmap: Roadmap) -> None:
        self.con.execute("DELETE FROM topics")
        self.con.executemany(
            "INSERT INTO topics (id, title, phase, items, study_dates)"
            " VALUES (?, ?, ?, ?, ?)",
            [
                (
                    t.id,
                    t.title,
                    t.phase,
                    json.dumps(t.items, ensure_ascii=False),
                    json.dumps(t.study_dates),
                )
                for t in roadmap.topics
            ],
        )
        self.con.commit()

    # --- sessões e diário ---
    def load_sessions(self) -> list[StudySession]:
        rows = self.con.execute(
            "SELECT date, minutes, note, topic FROM sessions ORDER BY rowid"
        ).fetchall()
        return [
            StudySession(date=r[0], minutes=r[1], note=r[2], topic=r[3])
            for r in rows
        ]

    def add_session(self, session: StudySession) -> None:
        self.con.execute(
            "INSERT INTO sessions (date, minutes, note, topic)"
            " VALUES (?, ?, ?, ?)",
            (session.date, session.minutes, session.note, session.topic),
        )
        self.con.commit()

    def load_journal(self) -> list[JournalEntry]:
        rows = self.con.execute(
            "SELECT date, text, topic FROM journal ORDER BY rowid"
        ).fetchall()
        return [JournalEntry(date=r[0], text=r[1], topic=r[2]) for r in rows]

    def add_journal_entry(self, entry: JournalEntry) -> None:
        self.con.execute(
            "INSERT INTO journal (date, text, topic) VALUES (?, ?, ?)",
            (entry.date, entry.text, entry.topic),
        )
        self.con.commit()
