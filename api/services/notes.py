"""api/services/notes.py — sessões de estudo e diário (geral e por módulo)."""

from datetime import date

from api import deps
from tracker.models import JournalEntry, StudySession


def _topic_title(topic_id: int | None) -> str | None:
    if not topic_id:
        return None
    topic = deps.storage.load_roadmap().find(int(topic_id))
    return topic.title if topic else None


def add_session(minutes: int, note: str, topic_id: int | None,
                topic_title: str | None = None) -> dict:
    session = StudySession(
        date=date.today().isoformat(),
        minutes=minutes,
        note=note.strip(),
        topic=topic_title or _topic_title(topic_id),
    )
    deps.storage.add_session(session)
    return vars(session)


def add_note(text: str, topic_id: int | None,
             topic_title: str | None = None) -> dict:
    entry = JournalEntry(
        date=date.today().isoformat(),
        text=text.strip(),
        topic=topic_title or _topic_title(topic_id),
    )
    deps.storage.add_journal_entry(entry)
    return vars(entry)
