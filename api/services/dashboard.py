"""api/services/dashboard.py — roadmap, atividade e detalhe de módulo.

Regra de negócio portada do server.py antigo, usando o mesmo
JsonStorage (roadmap.json + progress.json).
"""

from datetime import date

from api import db, deps
from tracker.models import Status

STATUS_LABEL = {
    Status.PENDENTE: "pendente",
    Status.EM_ANDAMENTO: "em_andamento",
    Status.CONCLUIDO: "concluido",
}


def topic_dict(topic) -> dict:
    next_item = next((i["title"] for i in topic.items if not i["done"]), None)
    return {
        "id": topic.id,
        "title": topic.title,
        "phase": topic.phase,
        "status": STATUS_LABEL[topic.status],
        "lessons_done": topic.lessons_done,
        "lessons_total": topic.lessons_total,
        "lesson_dates": topic.lesson_dates,
        "next_lesson": next_item,
        "items": topic.items,
        "study_dates": topic.study_dates,
    }


def roadmap() -> dict:
    roadmap = deps.storage.load_roadmap()
    sessions = deps.storage.load_sessions()
    journal = deps.storage.load_journal()
    bizus_total, bizus_topics = db.cards_stats(deps.con, "bizus")

    total_min = sum(s.minutes for s in sessions)
    today_iso = date.today().isocalendar()[:2]
    week_min = sum(
        s.minutes
        for s in sessions
        if date.fromisoformat(s.date).isocalendar()[:2] == today_iso
    )
    in_progress_count = sum(
        1 for t in roadmap.topics if t.status is Status.EM_ANDAMENTO
    )
    focus_topic = roadmap.current() or next(
        (t for t in roadmap.topics if t.status is Status.PENDENTE), None
    )

    return {
        "stats": {
            "progress": roadmap.progress,
            "lessons_done": roadmap.lessons_done,
            "lessons_total": roadmap.lessons_total,
            "modules_done": roadmap.done_count,
            "modules_in_progress": in_progress_count,
            "modules_total": len(roadmap.topics),
            "total_minutes": total_min,
            "week_minutes": week_min,
            "sessions": len(sessions),
            "notes": len(journal),
            "bizus_total": bizus_total,
            "bizus_topics": bizus_topics,
        },
        "focus": topic_dict(focus_topic) if focus_topic else None,
        "phases": [
            {
                "name": phase,
                "topics": [topic_dict(t) for t in roadmap.by_phase(phase)],
            }
            for phase in roadmap.phases()
        ],
    }


def activity(limit: int | None = None) -> dict:
    roadmap = deps.storage.load_roadmap()
    sessions = [vars(s) for s in reversed(deps.storage.load_sessions())]
    journal = [vars(e) for e in reversed(deps.storage.load_journal())]
    if limit is not None:
        sessions, journal = sessions[:limit], journal[:limit]
    return {
        "sessions": sessions,
        "journal": journal,
        "topics": [
            {"id": t.id, "title": t.title, "phase": t.phase}
            for t in roadmap.topics
        ],
    }


def topic_detail(topic_id: int) -> dict | None:
    roadmap = deps.storage.load_roadmap()
    topic = roadmap.find(topic_id)
    if topic is None:
        return None
    sessions = [
        vars(s)
        for s in reversed(deps.storage.load_sessions())
        if s.topic == topic.title
    ]
    notes = [
        vars(e)
        for e in reversed(deps.storage.load_journal())
        if e.topic == topic.title
    ]
    return {
        **topic_dict(topic),
        "total_minutes": sum(s["minutes"] for s in sessions),
        "sessions": sessions,
        "notes": notes,
    }


def mutate_topic(topic_id: int, mutate) -> dict | None:
    """Carrega o módulo, aplica `mutate(topic)` e salva. None se não achar."""
    roadmap = deps.storage.load_roadmap()
    topic = roadmap.find(topic_id)
    if topic is None:
        return None
    result = mutate(topic)
    deps.storage.save_roadmap(roadmap)
    return result
