from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class Status(Enum):
    PENDENTE = "pendente"
    EM_ANDAMENTO = "em_andamento"
    CONCLUIDO = "concluido"


@dataclass
class Topic:
    id: int
    title: str
    phase: str
    status: Status = Status.PENDENTE

    def mark(self, status: Status) -> None:
        self.status = status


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
    def progress(self) -> float:
        return self.done_count / len(self.topics) if self.topics else 0.0

    def current(self) -> Topic | None:
        return next((t for t in self.topics if t.status is Status.EM_ANDAMENTO), None)
