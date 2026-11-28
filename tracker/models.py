from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum


class Status(Enum):
    PENDENTE = "pendente"
    EM_ANDAMENTO = "em_andamento"
    CONCLUIDO = "concluido"


@dataclass
class Topic:
    """Um módulo do roadmap.

    O status não é armazenado: é derivado das lições concluídas,
    como no contador "4/6" da plataforma do curso.
    """

    id: int
    title: str
    phase: str
    lessons_done: int = 0
    lessons_total: int = 0
    lesson_dates: list[str] = field(default_factory=list)
    items: list[str] = field(default_factory=list)

    @property
    def status(self) -> Status:
        if self.lessons_done <= 0:
            return Status.PENDENTE
        if self.lessons_total > 0 and self.lessons_done >= self.lessons_total:
            return Status.CONCLUIDO
        return Status.EM_ANDAMENTO

    def _add_lesson(self) -> None:
        self.lessons_done += 1
        self.lesson_dates.append(date.today().isoformat())

    def tick(self) -> None:
        if self.lessons_done < max(self.lessons_total, 1):
            self._add_lesson()

    def complete(self) -> None:
        self.lessons_total = max(self.lessons_total, 1)
        while self.lessons_done < self.lessons_total:
            self._add_lesson()

    def set_progress(self, lessons_done: int) -> None:
        target = max(0, min(lessons_done, self.lessons_total))
        while self.lessons_done < target:
            self._add_lesson()
        self.lessons_done = target
        del self.lesson_dates[target:]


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
