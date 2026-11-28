import json
from abc import ABC, abstractmethod
from pathlib import Path

from .models import JournalEntry, Roadmap, StudySession, Topic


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
        topics = [
            Topic(
                id=t["id"],
                title=t["title"],
                phase=t["phase"],
                lessons_done=t.get("lessons_done", 0),
                lessons_total=t.get("lessons_total", 0),
                lesson_dates=t.get("lesson_dates", []),
                items=t.get("items", []),
            )
            for t in raw["topics"]
        ]
        return Roadmap(topics)

    def save_roadmap(self, roadmap: Roadmap) -> None:
        raw = {
            "topics": [
                {
                    "id": t.id,
                    "title": t.title,
                    "phase": t.phase,
                    "lessons_done": t.lessons_done,
                    "lessons_total": t.lessons_total,
                    "lesson_dates": t.lesson_dates,
                    "items": t.items,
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
