"""Servidor local do ambiente de exercícios (trilhas + níveis).

Rode:  python exercicios/server.py
Abra:  http://localhost:8000
"""

import json
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = Path(__file__).parent
REPO = BASE.parent
TRILHAS_DIR = BASE / "trilhas"
PROGRESSO = BASE / "progresso.json"
PORT = 8000

# Preferência do usuário: todos os níveis ficam acessíveis desde o início,
# sem precisar passar pelo anterior. Mude pra False pra reativar o bloqueio.
LIBERAR_TODOS = True

# Autor dos commits automáticos deste projeto (LeunamGuilherme, dono do
# projeto). Não altera o git config da máquina — a identidade vai junto
# em cada commit via `git -c`.
GIT_AUTOR_NOME = "LeunamGuilherme"
GIT_AUTOR_EMAIL = "guileunam2@hotmail.com"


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


def carregar_progresso() -> dict:
    if PROGRESSO.exists():
        return json.loads(PROGRESSO.read_text(encoding="utf-8"))
    return {"desbloqueado": 1, "completos": []}


def salvar_progresso(prog: dict) -> None:
    PROGRESSO.write_text(json.dumps(prog, indent=2), encoding="utf-8")


def commit_solucao(pasta: Path, trilha_id: str, nivel_id: int) -> None:
    """Guarda a solução concluída no histórico git (um commit por exercício).

    A identidade do autor vai via `git -c` apenas neste commit — não mexe
    no git config da máquina nem afeta outros projetos.
    """
    rel = pasta.relative_to(REPO) / "solucao.py"
    subprocess.run(["git", "add", str(rel)], cwd=REPO, capture_output=True)
    subprocess.run(
        [
            "git",
            "-c", f"user.name={GIT_AUTOR_NOME}",
            "-c", f"user.email={GIT_AUTOR_EMAIL}",
            "commit", "-m", f"Exercício {trilha_id} nível {nivel_id} concluído",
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

        if self.path == "/trilhas":
            self._json([{"id": t["id"], "titulo": t["titulo"]}
                        for t in carregar_trilhas()])
            return

        parts = self.path.strip("/").split("/")
        trilhas = carregar_trilhas()

        # /trilha/<t>/niveis
        if len(parts) == 3 and parts[0] == "trilha" and parts[2] == "niveis":
            trilha = _trilha(trilhas, parts[1])
            if not trilha:
                self._send("trilha não encontrada", status=404)
                return
            prog = carregar_progresso()
            self._json([{
                "id": n["id"],
                "titulo": n["titulo"],
                "resumo": n["resumo"],
                "desbloqueado": True,
                "completo": f"{trilha['id']}/{n['id']}" in prog["completos"],
            } for n in niveis_da_trilha(trilha)])
            return

        # /trilha/<t>/nivel/<n>/referencia|solucao
        if (len(parts) == 5 and parts[0] == "trilha" and parts[2] == "nivel"
                and parts[4] in ("referencia", "solucao")):
            trilha = _trilha(trilhas, parts[1])
            nivel = _nivel(trilha, parts[3]) if trilha else None
            arquivo = nivel["pasta"] / f"{parts[4]}.py" if nivel else None
            if arquivo and arquivo.exists():
                self._send(arquivo.read_text(encoding="utf-8"))
            else:
                self._send("não encontrado", status=404)
            return

        self._send("não encontrado", status=404)

    def do_POST(self) -> None:
        parts = self.path.strip("/").split("/")
        # /trilha/<t>/nivel/<n>/save|run
        if not (len(parts) == 5 and parts[0] == "trilha" and parts[2] == "nivel"
                and parts[4] in ("save", "run")):
            self._send("não encontrado", status=404)
            return

        trilhas = carregar_trilhas()
        trilha = _trilha(trilhas, parts[1])
        nivel = _nivel(trilha, parts[3]) if trilha else None
        if not nivel:
            self._send("nível não existe", status=404)
            return

        nivel_id = nivel["id"]
        pasta = nivel["pasta"]
        prog = carregar_progresso()
        if not LIBERAR_TODOS and nivel_id > prog["desbloqueado"]:
            self._send(f"Nível {nivel_id} bloqueado — complete o nível anterior.",
                       status=403)
            return

        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length) or b"{}")
        (pasta / "solucao.py").write_text(body["code"], encoding="utf-8")

        if parts[4] == "save":
            self._send(f"salvo em trilhas/{trilha['id']}/niveis/{nivel_id}/solucao.py")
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
            chave = f"{trilha['id']}/{nivel_id}"
            if chave not in prog["completos"]:
                prog["completos"].append(chave)
            prog["desbloqueado"] = max(prog["desbloqueado"], nivel_id + 1)
            salvar_progresso(prog)
            commit_solucao(pasta, trilha["id"], nivel_id)
            saida += "\ncommit registrado no histórico."
        self._send(saida)

    def log_message(self, *args) -> None:
        pass


if __name__ == "__main__":
    print(f"Ambiente de exercícios em http://localhost:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
