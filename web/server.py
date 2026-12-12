"""Dashboard web do evolve — tracker de evolução nos estudos.

Rode:  python web/server.py
Abra:  http://localhost:8001
"""

import json
import re
import sys
import unicodedata
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tracker.models import JournalEntry, Status, StudySession
from tracker.storage import JsonStorage

BASE = Path(__file__).parent
REPO = BASE.parent
DATA_DIR = REPO / "data"
BIZUS = DATA_DIR / "bizus.json"
ENTREVISTAS = DATA_DIR / "entrevistas.json"
BOARDS = DATA_DIR / "boards.json"
CARDS_FILES = {"bizus": BIZUS, "entrevistas": ENTREVISTAS}
PORT = 8001

storage = JsonStorage(DATA_DIR)

STATUS_LABEL = {
    Status.PENDENTE: "pendente",
    Status.EM_ANDAMENTO: "em_andamento",
    Status.CONCLUIDO: "concluido",
}


def _topic_dict(topic) -> dict:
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


def carregar_cards(path: Path) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"topicos": []}


def salvar_cards(path: Path, data: dict) -> None:
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def _topico(data: dict, topico_id: str) -> dict | None:
    return next((t for t in data["topicos"] if t["id"] == topico_id), None)


def carregar_boards() -> dict:
    if BOARDS.exists():
        return json.loads(BOARDS.read_text(encoding="utf-8"))
    return {"boards": []}


def salvar_boards(data: dict) -> None:
    BOARDS.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def _board(data: dict, board_id: str) -> dict | None:
    return next((b for b in data["boards"] if b["id"] == board_id), None)


def _slug(texto: str) -> str:
    t = unicodedata.normalize("NFKD", texto)
    t = t.encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def api_roadmap() -> dict:
    roadmap = storage.load_roadmap()
    sessions = storage.load_sessions()
    journal = storage.load_journal()
    bizus_data = carregar_cards(BIZUS)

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
    bizus_total = sum(len(t.get("bizus", [])) for t in bizus_data.get("topicos", []))

    focus_topic = roadmap.current() or next(
        (t for t in roadmap.topics if t.status is Status.PENDENTE), None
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
            "modules_in_progress": in_progress_count,
            "modules_total": len(roadmap.topics),
            "total_minutes": total_min,
            "week_minutes": week_min,
            "sessions": len(sessions),
            "notes": len(journal),
            "bizus_total": bizus_total,
            "bizus_topics": len(bizus_data.get("topicos", [])),
        },
        "focus": _topic_dict(focus_topic) if focus_topic else None,
        "phases": phases,
    }


def api_activity() -> dict:
    roadmap = storage.load_roadmap()
    sessions = [vars(s) for s in reversed(storage.load_sessions())]
    journal = [vars(e) for e in reversed(storage.load_journal())]
    topics = [
        {"id": t.id, "title": t.title, "phase": t.phase}
        for t in roadmap.topics
    ]
    return {"sessions": sessions, "journal": journal, "topics": topics}


def api_topic(topic_id: int) -> dict | None:
    roadmap = storage.load_roadmap()
    topic = roadmap.find(topic_id)
    if topic is None:
        return None
    sessions = [
        vars(s) for s in reversed(storage.load_sessions()) if s.topic == topic.title
    ]
    notes = [
        vars(e) for e in reversed(storage.load_journal()) if e.topic == topic.title
    ]
    return {
        **_topic_dict(topic),
        "total_minutes": sum(s["minutes"] for s in sessions),
        "sessions": sessions,
        "notes": notes,
    }


class Handler(BaseHTTPRequestHandler):
    def _send(
        self,
        body: str,
        content_type: str = "text/plain; charset=utf-8",
        status: int = 200,
    ) -> None:
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _json(self, obj, status: int = 200) -> None:
        self._send(
            json.dumps(obj, ensure_ascii=False),
            "application/json; charset=utf-8",
            status,
        )

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            return json.loads(raw or b"{}")
        except json.JSONDecodeError:
            return {}

    def do_GET(self) -> None:
        path = urlparse(self.path).path

        if path == "/":
            self._send(
                (BASE / "index.html").read_text(encoding="utf-8"),
                "text/html; charset=utf-8",
            )
            return

        if path == "/api/roadmap":
            self._json(api_roadmap())
        elif path == "/api/activity":
            self._json(api_activity())
        elif path in ("/api/bizus", "/api/entrevistas"):
            cards_file = CARDS_FILES[path.rsplit("/", 1)[1]]
            data = carregar_cards(cards_file)
            self._json(
                [
                    {"id": t["id"], "nome": t["nome"], "total": len(t["bizus"])}
                    for t in data["topicos"]
                ]
            )
        elif path.startswith("/api/bizus/") or path.startswith("/api/entrevistas/"):
            cards_file = CARDS_FILES[path.strip("/").split("/")[1]]
            data = carregar_cards(cards_file)
            topico = _topico(data, path.rsplit("/", 1)[1])
            if topico is None:
                self._send("tópico não encontrado", status=404)
            else:
                self._json(topico)
        elif path == "/api/boards":
            data = carregar_boards()
            self._json(
                [
                    {
                        "id": b["id"],
                        "nome": b["nome"],
                        "total": len(b.get("elements", [])),
                        "frames": len(b.get("frames", [])),
                    }
                    for b in data["boards"]
                ]
            )
        elif path.startswith("/api/boards/"):
            data = carregar_boards()
            board = _board(data, path.rsplit("/", 1)[1])
            if board is None:
                self._send("quadro não encontrado", status=404)
            else:
                self._json(board)
        elif path.startswith("/api/topic/"):
            try:
                topic_id = int(path.rsplit("/", 1)[1])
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
        path = urlparse(self.path).path
        parts = path.strip("/").split("/")

        # ---------- Decks de flashcards (bizuário e entrevistas) ----------
        if len(parts) == 2 and parts[0] == "api" and parts[1] in CARDS_FILES:
            cards_file = CARDS_FILES[parts[1]]
            body = self._read_json()
            nome = (body.get("nome") or "").strip()
            if not nome:
                self._send("nome vazio", status=400)
                return
            data = carregar_cards(cards_file)
            tid = _slug(nome)
            if not tid:
                self._send("nome inválido", status=400)
                return
            if _topico(data, tid):
                self._send("tópico já existe", status=400)
                return
            novo = {"id": tid, "nome": nome, "bizus": []}
            data["topicos"].append(novo)
            salvar_cards(cards_file, data)
            self._json(novo)
            return

        if (
            len(parts) == 4
            and parts[0] == "api"
            and parts[1] in CARDS_FILES
            and parts[3] == "add"
        ):
            cards_file = CARDS_FILES[parts[1]]
            data = carregar_cards(cards_file)
            topico = _topico(data, parts[2])
            if topico is None:
                self._send("tópico não encontrado", status=404)
                return
            body = self._read_json()
            titulo = (body.get("titulo") or "").strip()
            conteudo = (body.get("conteudo") or "").strip()
            board = (body.get("board") or "").strip()
            if not titulo or (not conteudo and not board):
                self._send("título e conteúdo são obrigatórios", status=400)
                return
            bizu = {
                "id": max((b["id"] for b in topico["bizus"]), default=0) + 1,
                "titulo": titulo,
                "conteudo": conteudo,
            }
            if board:
                boards = carregar_boards()
                if _board(boards, board) is None:
                    self._send("quadro não encontrado", status=404)
                    return
                bizu["board"] = board
            topico["bizus"].append(bizu)
            salvar_cards(cards_file, data)
            self._json(bizu)
            return

        if (
            len(parts) == 5
            and parts[0] == "api"
            and parts[1] in CARDS_FILES
            and parts[3] == "delete"
        ):
            cards_file = CARDS_FILES[parts[1]]
            data = carregar_cards(cards_file)
            topico = _topico(data, parts[2])
            if topico is None:
                self._send("tópico não encontrado", status=404)
                return
            try:
                bizu_id = int(parts[4])
            except ValueError:
                self._send("id inválido", status=400)
                return
            antes = len(topico["bizus"])
            topico["bizus"] = [b for b in topico["bizus"] if b["id"] != bizu_id]
            if len(topico["bizus"]) == antes:
                self._send("bizu não encontrado", status=404)
                return
            salvar_cards(cards_file, data)
            self._json({"ok": True})
            return

        # ---------- Quadros (whiteboard) ----------
        if parts == ["api", "boards"]:
            body = self._read_json()
            nome = (body.get("nome") or "").strip()
            if not nome:
                self._send("nome vazio", status=400)
                return
            data = carregar_boards()
            bid = _slug(nome)
            if not bid:
                self._send("nome inválido", status=400)
                return
            if _board(data, bid):
                bid = f"{bid}-{max(len(data['boards']), 1) + 1}"
            novo = {"id": bid, "nome": nome, "elements": []}
            data["boards"].append(novo)
            salvar_boards(data)
            self._json(novo)
            return

        if len(parts) == 4 and parts[:2] == ["api", "boards"]:
            data = carregar_boards()
            board = _board(data, parts[2])
            if board is None:
                self._send("quadro não encontrado", status=404)
                return
            if parts[3] == "save":
                body = self._read_json()
                elements = body.get("elements")
                if not isinstance(elements, list):
                    self._send("elements deve ser uma lista", status=400)
                    return
                board["elements"] = elements
                frames = body.get("frames")
                if isinstance(frames, list):
                    board["frames"] = frames
                salvar_boards(data)
                self._json({"ok": True, "total": len(elements)})
            elif parts[3] == "delete":
                data["boards"] = [b for b in data["boards"] if b["id"] != parts[2]]
                salvar_boards(data)
                self._json({"ok": True})
            else:
                self._send("não encontrado", status=404)
            return

        # ---------- Sessões e Diário gerais ----------
        if parts == ["api", "session"]:
            body = self._read_json()
            try:
                minutes = int(body.get("minutes", 0))
            except (TypeError, ValueError):
                minutes = 0
            if minutes <= 0:
                self._send("informe os minutos estudados (maior que zero)", status=400)
                return
            note = (body.get("note") or "").strip()
            topic_title = None
            topic_id = body.get("topic_id")
            if topic_id:
                roadmap = storage.load_roadmap()
                t = roadmap.find(int(topic_id))
                if t:
                    topic_title = t.title
            session = StudySession(
                date=date.today().isoformat(),
                minutes=minutes,
                note=note,
                topic=topic_title,
            )
            storage.add_session(session)
            self._json(vars(session))
            return

        if parts == ["api", "note"]:
            body = self._read_json()
            text = (body.get("text") or "").strip()
            if not text:
                self._send("anotação vazia", status=400)
                return
            topic_title = None
            topic_id = body.get("topic_id")
            if topic_id:
                roadmap = storage.load_roadmap()
                t = roadmap.find(int(topic_id))
                if t:
                    topic_title = t.title
            entry = JournalEntry(
                date=date.today().isoformat(), text=text, topic=topic_title
            )
            storage.add_journal_entry(entry)
            self._json(vars(entry))
            return

        # ---------- Módulo do Tracker ----------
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
        elif len(parts) == 4 and parts[3] == "complete":
            topic.complete()
            storage.save_roadmap(roadmap)
            self._json(_topic_dict(topic))
        elif len(parts) == 4 and parts[3] == "day":
            body = self._read_json()
            day = (body.get("day") or "").strip() or date.today().isoformat()
            topic.toggle_study_date(day)
            storage.save_roadmap(roadmap)
            self._json({"study_dates": topic.study_dates})
        elif len(parts) == 4 and parts[3] == "session":
            body = self._read_json()
            try:
                minutes = int(body.get("minutes", 0))
            except (TypeError, ValueError):
                minutes = 0
            if minutes <= 0:
                self._send("informe os minutos estudados (maior que zero)", status=400)
                return
            note = (body.get("note") or "").strip()
            session = StudySession(
                date=date.today().isoformat(),
                minutes=minutes,
                note=note,
                topic=topic.title,
            )
            storage.add_session(session)
            self._json(vars(session))
        elif len(parts) == 4 and parts[3] == "note":
            body = self._read_json()
            text = (body.get("text") or "").strip()
            if not text:
                self._send("anotação vazia", status=400)
                return
            entry = JournalEntry(
                date=date.today().isoformat(), text=text, topic=topic.title
            )
            storage.add_journal_entry(entry)
            self._json(vars(entry))
        else:
            self._send("não encontrado", status=404)

    def log_message(self, *args) -> None:
        pass


if __name__ == "__main__":
    print(f"Dashboard em http://localhost:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
