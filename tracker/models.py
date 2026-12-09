from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum


class Status(Enum):
    PENDENTE = "pendente"
    EM_ANDAMENTO = "em_andamento"
    CONCLUIDO = "concluido"


def novo_item(title: str, done: bool = False, item_date: str | None = None) -> dict:
    return {"title": title, "done": done, "date": item_date}


@dataclass
class Topic:
    """Um módulo do roadmap.

    O progresso mora nos itens: cada um tem title/done/date.
    O status e os contadores são derivados deles.
    """

    id: int
    title: str
    phase: str
    items: list[dict] = field(default_factory=list)
    study_dates: list[str] = field(default_factory=list)

    @property
    def lessons_done(self) -> int:
        return sum(1 for i in self.items if i["done"])

    @property
    def lessons_total(self) -> int:
        return len(self.items)

    @property
    def lesson_dates(self) -> list[str]:
        return [i["date"] for i in self.items if i["done"] and i.get("date")]

    @property
    def status(self) -> Status:
        if self.lessons_done <= 0:
            return Status.PENDENTE
        if self.lessons_total > 0 and self.lessons_done >= self.lessons_total:
            return Status.CONCLUIDO
        return Status.EM_ANDAMENTO

    def _mark(self, item: dict, done: bool) -> None:
        item["done"] = done
        item["date"] = date.today().isoformat() if done else None

    def toggle(self, index: int) -> None:
        self._mark(self.items[index], not self.items[index]["done"])

    def tick(self) -> None:
        item = next((i for i in self.items if not i["done"]), None)
        if item is not None:
            self._mark(item, True)

    def toggle_study_date(self, day: str) -> None:
        """Alterna um dia de estudo (yyyy-mm-dd) na lista do módulo."""
        if day in self.study_dates:
            self.study_dates.remove(day)
        else:
            self.study_dates.append(day)
            self.study_dates.sort()

    def complete(self) -> None:
        for item in self.items:
            if not item["done"]:
                self._mark(item, True)

    def set_progress(self, lessons_done: int) -> None:
        for index, item in enumerate(self.items):
            self._mark(item, index < lessons_done)


@dataclass
class StudySession:
    date: str  # ISO yyyy-mm-dd
    minutes: int
    note: str = ""
    topic: str | None = None


@dataclass
class JournalEntry:
    date: str
    text: str
    topic: str | None = None


@dataclass
class Roadmap:
    topics: list[Topic] = field(default_factory=list)

    def find(self, topic_id: int) -> Topic | None:
        return next((t for t in self.topics if t.id == topic_id), None)

    def phases(self) -> list[str]:
        seen: list[str] = []
        for topic in self.topics:
            if topic.phase not in seen:
                seen.append(topic.phase)
        return seen

    def by_phase(self, phase: str) -> list[Topic]:
        return [t for t in self.topics if t.phase == phase]

    @property
    def done_count(self) -> int:
        return sum(1 for t in self.topics if t.status is Status.CONCLUIDO)

    @property
    def lessons_done(self) -> int:
        return sum(t.lessons_done for t in self.topics)

    @property
    def lessons_total(self) -> int:
        return sum(t.lessons_total for t in self.topics)

    @property
    def progress(self) -> float:
        return self.lessons_done / self.lessons_total if self.lessons_total else 0.0

    def current(self) -> Topic | None:
        return next((t for t in self.topics if t.status is Status.EM_ANDAMENTO), None)
