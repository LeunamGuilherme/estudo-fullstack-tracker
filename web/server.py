"""Dashboard web do tracker.

Rode:  python web/server.py
Abra:  http://localhost:8001
"""

import json
import sys
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tracker.models import JournalEntry, Status
from tracker.storage import JsonStorage

BASE = Path(__file__).parent
DATA_DIR = BASE.parent / "data"
PORT = 8001

storage = JsonStorage(DATA_DIR)

STATUS_LABEL = {
    Status.PENDENTE: "pendente",
    Status.EM_ANDAMENTO: "em_andamento",
    Status.CONCLUIDO: "concluido",
}


def _topic_dict(topic) -> dict:
    return {
        "id": topic.id,
        "title": topic.title,
        "phase": topic.phase,
        "status": STATUS_LABEL[topic.status],
        "lessons_done": topic.lessons_done,
        "lessons_total": topic.lessons_total,
        "lesson_dates": topic.lesson_dates,
        "items": topic.items,
    }


def api_roadmap() -> dict:
    roadmap = storage.load_roadmap()
    sessions = storage.load_sessions()

    total_min = sum(s.minutes for s in sessions)
    today = date.today().isocalendar()[:2]
    week_min = sum(
        s.minutes for s in sessions
        if date.fromisoformat(s.date).isocalendar()[:2] == today
    )

    phases = [
        {"name": phase, "topics": [_topic_dict(t) for t in roadmap.by_phase(phase)]}
        for phase in roadmap.phases()
    ]
    return {
        "stats": {
            "progress": roadmap.progress,
            "lessons_done": roadmap.lessons_done,
            "lessons_total": roadmap.lessons_total,
            "modules_done": roadmap.done_count,
            "modules_total": len(roadmap.topics),
            "total_minutes": total_min,
            "week_minutes": week_min,
            "sessions": len(sessions),
        },
        "phases": phases,
    }


def api_topic(topic_id: int) -> dict | None:
    roadmap = storage.load_roadmap()
    topic = roadmap.find(topic_id)
    if topic is None:
        return None
    return {
        **_topic_dict(topic),
        "sessions": [
            vars(s) for s in storage.load_sessions() if s.topic == topic.title
        ],
        "notes": [
            vars(e) for e in storage.load_journal() if e.topic == topic.title
        ],
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, body: str, content_type: str = "text/plain; charset=utf-8",
              status: int = 200) -> None:
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _json(self, obj, status: int = 200) -> None:
        self._send(json.dumps(obj, ensure_ascii=False),
                   "application/json; charset=utf-8", status)

    def do_GET(self) -> None:
        if self.path == "/":
            self._send((BASE / "index.html").read_text(encoding="utf-8"),
                       "text/html; charset=utf-8")
        elif self.path == "/api/roadmap":
            self._json(api_roadmap())
        elif self.path.startswith("/api/topic/"):
            try:
                topic_id = int(self.path.rsplit("/", 1)[1])
            except ValueError:
                self._send("id inválido", status=400)
                return
            data = api_topic(topic_id)
            if data is None:
                self._send("módulo não encontrado", status=404)
            else:
                self._json(data)
        else:
            self._send("não encontrado", status=404)

    def do_POST(self) -> None:
        parts = self.path.strip("/").split("/")
        if len(parts) < 4 or parts[0] != "api" or parts[1] != "topic":
            self._send("não encontrado", status=404)
            return

        try:
            topic_id = int(parts[2])
        except ValueError:
            self._send("id inválido", status=400)
            return

        roadmap = storage.load_roadmap()
        topic = roadmap.find(topic_id)
        if topic is None:
            self._send("módulo não encontrado", status=404)
            return

        # /api/topic/<id>/item/<index>/toggle
        if len(parts) == 6 and parts[3] == "item" and parts[5] == "toggle":
            try:
                topic.toggle(int(parts[4]))
            except (ValueError, IndexError):
                self._send("item inválido", status=400)
                return
            storage.save_roadmap(roadmap)
            self._json(_topic_dict(topic))
        elif len(parts) == 4 and parts[3] == "tick":
            topic.tick()
            storage.save_roadmap(roadmap)
            self._json(_topic_dict(topic))
        elif len(parts) == 4 and parts[3] == "note":
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length) or b"{}")
            text = (body.get("text") or "").strip()
            if not text:
                self._send("anotação vazia", status=400)
                return
            entry = JournalEntry(
                date=date.today().isoformat(), text=text, topic=topic.title)
            storage.add_journal_entry(entry)
            self._json(vars(entry))
        else:
            self._send("não encontrado", status=404)

    def log_message(self, *args) -> None:
        pass


if __name__ == "__main__":
    print(f"Dashboard em http://localhost:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
