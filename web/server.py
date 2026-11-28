"""Dashboard web do tracker + Laboratório de Código (exercícios).

Rode:  python web/server.py
Abra:  http://localhost:8001       (dashboard, aba Lab aponta pra /lab)
       http://localhost:8001/lab  (ambiente de exercícios direto)
"""

import json
import subprocess
import sys
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tracker.models import JournalEntry, Status
from tracker.storage import JsonStorage

BASE = Path(__file__).parent
REPO = BASE.parent
DATA_DIR = REPO / "data"
BIZUS = DATA_DIR / "bizus.json"
LAB = REPO / "exercicios"
TRILHAS_DIR = LAB / "trilhas"
PROGRESSO = LAB / "progresso.json"
PORT = 8001

# Preferência do usuário: todos os níveis ficam acessíveis desde o início,
# sem precisar passar pelo anterior. Mude pra False pra reativar o bloqueio.
LIBERAR_TODOS = True

# Autor dos commits automáticos deste projeto (LeunamGuilherme, dono do
# projeto). Não altera o git config da máquina — a identidade vai junto
# em cada commit via `git -c`.
GIT_AUTOR_NOME = "LeunamGuilherme"
GIT_AUTOR_EMAIL = "guileunam2@hotmail.com"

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


# ---------- Bizuário (flashcards) ----------

def carregar_bizus() -> dict:
    if BIZUS.exists():
        return json.loads(BIZUS.read_text(encoding="utf-8"))
    return {"topicos": []}


def salvar_bizus(data: dict) -> None:
    BIZUS.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _topico(data: dict, topico_id: str) -> dict | None:
    return next((t for t in data["topicos"] if t["id"] == topico_id), None)


def _slug(texto: str) -> str:
    import unicodedata
    import re
    t = unicodedata.normalize("NFKD", texto)
    t = t.encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


# ---------- Laboratório de Código (exercícios) ----------

def carregar_trilhas() -> list[dict]:
    trilhas = []
    for pasta in sorted(TRILHAS_DIR.iterdir()):
        if not pasta.is_dir():
            continue
        meta = json.loads((pasta / "meta.json").read_text(encoding="utf-8"))
        trilhas.append({"id": pasta.name, "titulo": meta["titulo"], "pasta": pasta})
    return trilhas


def niveis_da_trilha(trilha: dict) -> list[dict]:
    niveis_dir = trilha["pasta"] / "niveis"
    niveis = []
    for pasta in sorted(niveis_dir.iterdir(), key=lambda p: int(p.name)):
        if not pasta.is_dir():
            continue
        meta = json.loads((pasta / "meta.json").read_text(encoding="utf-8"))
        niveis.append({
            "id": int(pasta.name),
            "titulo": meta["titulo"],
            "resumo": meta["resumo"],
            "pasta": pasta,
        })
    return niveis


def questoes_do_nivel(nivel: dict) -> list[dict]:
    questoes_dir = nivel["pasta"] / "questoes"
    questoes = []
    for pasta in sorted(questoes_dir.iterdir(), key=lambda p: int(p.name)):
        if not pasta.is_dir():
            continue
        meta = json.loads((pasta / "meta.json").read_text(encoding="utf-8"))
        questoes.append({
            "id": int(pasta.name),
            "titulo": meta["titulo"],
            "pasta": pasta,
        })
    return questoes


def carregar_progresso() -> dict:
    if PROGRESSO.exists():
        return json.loads(PROGRESSO.read_text(encoding="utf-8"))
    return {"desbloqueado": 1, "completos": []}


def salvar_progresso(prog: dict) -> None:
    PROGRESSO.write_text(json.dumps(prog, indent=2), encoding="utf-8")


def commit_solucao(pasta: Path, trilha_id: str, nivel_id: int,
                 questao_id: int) -> None:
    """Guarda a solução concluída no histórico git (um commit por questão)."""
    rel = pasta.relative_to(REPO) / "solucao.py"
    subprocess.run(["git", "add", str(rel)], cwd=REPO, capture_output=True)
    subprocess.run(
        [
            "git",
            "-c", f"user.name={GIT_AUTOR_NOME}",
            "-c", f"user.email={GIT_AUTOR_EMAIL}",
            "commit", "-m",
            f"Exercício {trilha_id} nível {nivel_id} questão {questao_id} concluída",
        ],
        cwd=REPO, capture_output=True,
    )


def _trilha(trilhas: list[dict], trilha_id: str) -> dict | None:
    return next((t for t in trilhas if t["id"] == trilha_id), None)


def _nivel(trilha: dict, nivel_id: str) -> dict | None:
    try:
        nid = int(nivel_id)
    except ValueError:
        return None
    return next((n for n in niveis_da_trilha(trilha) if n["id"] == nid), None)


def _questao(nivel: dict, questao_id: str) -> dict | None:
    try:
        qid = int(questao_id)
    except ValueError:
        return None
    return next((q for q in questoes_do_nivel(nivel) if q["id"] == qid), None)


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
            return

        # ---------- Laboratório ----------
        if self.path == "/lab":
            self._send((LAB / "index.html").read_text(encoding="utf-8"),
                       "text/html; charset=utf-8")
            return

        if self.path == "/trilhas":
            self._json([{"id": t["id"], "titulo": t["titulo"]}
                        for t in carregar_trilhas()])
            return

        parts = self.path.strip("/").split("/")

        # /trilha/<t>/niveis
        if len(parts) == 3 and parts[0] == "trilha" and parts[2] == "niveis":
            trilhas = carregar_trilhas()
            trilha = _trilha(trilhas, parts[1])
            if not trilha:
                self._send("trilha não encontrada", status=404)
                return
            prog = carregar_progresso()
            niveis = []
            for n in niveis_da_trilha(trilha):
                questoes = questoes_do_nivel(n)
                feitas = sum(
                    1 for q in questoes
                    if f"{trilha['id']}/{n['id']}/{q['id']}" in prog["completos"]
                )
                niveis.append({
                    "id": n["id"],
                    "titulo": n["titulo"],
                    "resumo": n["resumo"],
                    "desbloqueado": True,
                    "feitas": feitas,
                    "total": len(questoes),
                    "completo": feitas == len(questoes) and len(questoes) > 0,
                })
            self._json(niveis)
            return

        # /trilha/<t>/nivel/<n>/questoes
        if len(parts) == 5 and parts[0] == "trilha" and parts[2] == "nivel" \
                and parts[4] == "questoes":
            trilhas = carregar_trilhas()
            trilha = _trilha(trilhas, parts[1])
            nivel = _nivel(trilha, parts[3]) if trilha else None
            if not nivel:
                self._send("nível não encontrado", status=404)
                return
            prog = carregar_progresso()
            self._json([{
                "id": q["id"],
                "titulo": q["titulo"],
                "completo": f"{trilha['id']}/{nivel['id']}/{q['id']}"
                            in prog["completos"],
            } for q in questoes_do_nivel(nivel)])
            return

        # /trilha/<t>/nivel/<n>/questao/<q>/referencia|solucao|enunciado|gabarito
        if (len(parts) == 7 and parts[0] == "trilha" and parts[2] == "nivel"
                and parts[4] == "questao"
                and parts[6] in ("referencia", "solucao", "enunciado",
                                 "gabarito")):
            trilhas = carregar_trilhas()
            trilha = _trilha(trilhas, parts[1])
            nivel = _nivel(trilha, parts[3]) if trilha else None
            questao = _questao(nivel, parts[5]) if nivel else None
            ext = "txt" if parts[6] == "enunciado" else "py"
            arquivo = questao["pasta"] / f"{parts[6]}.{ext}" if questao else None
            if arquivo and arquivo.exists():
                self._send(arquivo.read_text(encoding="utf-8"))
            else:
                self._send("não encontrado", status=404)
            return

        # ---------- Tracker ----------
        if self.path == "/api/bizus":
            data = carregar_bizus()
            self._json([
                {"id": t["id"], "nome": t["nome"], "total": len(t["bizus"])}
                for t in data["topicos"]
            ])
        elif self.path.startswith("/api/bizus/"):
            data = carregar_bizus()
            topico = _topico(data, self.path.rsplit("/", 1)[1])
            if topico is None:
                self._send("tópico não encontrado", status=404)
            else:
                self._json(topico)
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

        # ---------- Laboratório ----------
        # /trilha/<t>/nivel/<n>/questao/<q>/save|run
        if (len(parts) == 7 and parts[0] == "trilha" and parts[2] == "nivel"
                and parts[4] == "questao"
                and parts[6] in ("save", "run")):
            trilhas = carregar_trilhas()
            trilha = _trilha(trilhas, parts[1])
            nivel = _nivel(trilha, parts[3]) if trilha else None
            questao = _questao(nivel, parts[5]) if nivel else None
            if not questao:
                self._send("questão não existe", status=404)
                return

            nivel_id = nivel["id"]
            questao_id = questao["id"]
            pasta = questao["pasta"]
            prog = carregar_progresso()
            if not LIBERAR_TODOS and nivel_id > prog["desbloqueado"]:
                self._send(
                    f"Nível {nivel_id} bloqueado — complete o nível anterior.",
                    status=403)
                return

            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length) or b"{}")
            (pasta / "solucao.py").write_text(body["code"], encoding="utf-8")

            if parts[6] == "save":
                self._send(
                    "salvo em trilhas/" + trilha["id"]
                    + f"/niveis/{nivel_id}/questoes/{questao_id}/solucao.py")
                return

            try:
                result = subprocess.run(
                    [sys.executable, str(pasta / "verificar.py")],
                    capture_output=True, text=True, timeout=20, cwd=pasta,
                )
            except subprocess.TimeoutExpired:
                self._send("tempo esgotado — seu código travou?")
                return

            saida = result.stdout + result.stderr
            if "PASSOU" in saida:
                chave = f"{trilha['id']}/{nivel_id}/{questao_id}"
                if chave not in prog["completos"]:
                    prog["completos"].append(chave)
                prog["desbloqueado"] = max(prog["desbloqueado"], nivel_id + 1)
                salvar_progresso(prog)
                commit_solucao(pasta, trilha["id"], nivel_id, questao_id)
                saida += "\ncommit registrado no histórico."
            self._send(saida)
            return

        # ---------- Bizuário ----------
        # POST /api/bizus  {nome} -> cria tópico
        if parts == ["api", "bizus"]:
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length) or b"{}")
            nome = (body.get("nome") or "").strip()
            if not nome:
                self._send("nome vazio", status=400)
                return
            data = carregar_bizus()
            tid = _slug(nome)
            if _topico(data, tid):
                self._send("tópico já existe", status=400)
                return
            novo = {"id": tid, "nome": nome, "bizus": []}
            data["topicos"].append(novo)
            salvar_bizus(data)
            self._json(novo)
            return

        # POST /api/bizus/<id>/add  {titulo, conteudo} -> novo bizu
        if len(parts) == 4 and parts[0] == "api" and parts[1] == "bizus" \
                and parts[3] == "add":
            data = carregar_bizus()
            topico = _topico(data, parts[2])
            if topico is None:
                self._send("tópico não encontrado", status=404)
                return
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length) or b"{}")
            titulo = (body.get("titulo") or "").strip()
            conteudo = (body.get("conteudo") or "").strip()
            if not titulo or not conteudo:
                self._send("título e conteúdo são obrigatórios", status=400)
                return
            bizu = {
                "id": max((b["id"] for b in topico["bizus"]), default=0) + 1,
                "titulo": titulo,
                "conteudo": conteudo,
            }
            topico["bizus"].append(bizu)
            salvar_bizus(data)
            self._json(bizu)
            return

        # ---------- Tracker ----------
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
