"""api/routers/roadmap.py — /api/roadmap, /api/activity, /api/topic/*."""

from fastapi import APIRouter, Body, Depends, HTTPException, Path, Query

from api.schemas import DayIn, NoteIn, SessionIn
from api import deps
from api.services import dashboard, notes

router = APIRouter(prefix="/api", tags=["roadmap"])

from api.routers.auth import get_current_user
DEPS = [Depends(get_current_user)]


@router.get("/roadmap")
def get_roadmap():
    return dashboard.roadmap()


@router.get("/activity")
def get_activity(limit: int | None = Query(default=None, ge=1, le=500)):
    return dashboard.activity(limit)


@router.get("/topic/{topic_id}")
def get_topic(topic_id: int = Path(ge=1)):
    data = dashboard.topic_detail(topic_id)
    if data is None:
        raise HTTPException(status_code=404, detail="módulo não encontrado")
    return data


def _mutate(topic_id: int, fn):
    result = dashboard.mutate_topic(topic_id, fn)
    if result is None:
        raise HTTPException(status_code=404, detail="módulo não encontrado")
    return result


@router.post("/topic/{topic_id}/item/{index}/toggle", dependencies=DEPS)
def toggle_item(topic_id: int = Path(ge=1), index: int = Path(ge=0)):
    def m(t):
        try:
            t.toggle(index)
        except (ValueError, IndexError):
            raise HTTPException(status_code=400, detail="item inválido")
        return dashboard.topic_dict(t)

    return _mutate(topic_id, m)


@router.post("/topic/{topic_id}/tick", dependencies=DEPS)
def tick(topic_id: int = Path(ge=1)):
    def m(t):
        t.tick()
        return dashboard.topic_dict(t)

    return _mutate(topic_id, m)


@router.post("/topic/{topic_id}/complete", dependencies=DEPS)
def complete(topic_id: int = Path(ge=1)):
    def m(t):
        t.complete()
        return dashboard.topic_dict(t)

    return _mutate(topic_id, m)


@router.post("/topic/{topic_id}/day", dependencies=DEPS)
def toggle_day(topic_id: int = Path(ge=1), body: DayIn = Body(...)):
    from datetime import date

    day = body.day.strip() or date.today().isoformat()

    def m(t):
        t.toggle_study_date(day)
        return {"study_dates": t.study_dates}

    return _mutate(topic_id, m)


@router.post("/topic/{topic_id}/session", dependencies=DEPS)
def topic_session(topic_id: int = Path(ge=1), body: SessionIn = Body(...)):
    roadmap = deps.storage.load_roadmap()
    topic = roadmap.find(topic_id)
    if topic is None:
        raise HTTPException(status_code=404, detail="módulo não encontrado")
    return notes.add_session(body.minutes, body.note, None, topic.title)


@router.post("/topic/{topic_id}/note", dependencies=DEPS)
def topic_note(topic_id: int = Path(ge=1), body: NoteIn = Body(...)):
    if not body.text.strip():
        raise HTTPException(status_code=400, detail="anotação vazia")
    roadmap = deps.storage.load_roadmap()
    topic = roadmap.find(topic_id)
    if topic is None:
        raise HTTPException(status_code=404, detail="módulo não encontrado")
    return notes.add_note(body.text, None, topic.title)
