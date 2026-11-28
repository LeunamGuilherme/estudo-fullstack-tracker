"""Servidor local do ambiente de exercícios (com níveis).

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
NIVEIS_DIR = BASE / "niveis"
PROGRESSO = BASE / "progresso.json"
PORT = 8000

# Preferência do usuário: todos os níveis ficam acessíveis desde o início,
# sem precisar passar pelo anterior. Mude pra False pra reativar o bloqueio.
LIBERAR_TODOS = True

# Autor dos commits automáticos deste projeto (LeunamGuilherme, dono do
# projeto). Não altera o git config da máquina — a identidade vai junto
# em cada commit via `git -c`.
GIT_AUTOR_NOME = "LeunamGuilherme"
GIT_AUTOR_EMAIL = "LeunamGuilherme@users.noreply.github.com"


def carregar_niveis() -> list[dict]:
    niveis = []
    for pasta in sorted(NIVEIS_DIR.iterdir(), key=lambda p: int(p.name)):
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


def commit_solucao(pasta: Path, nivel_id: int) -> None:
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
            "commit", "-m", f"Exercício nível {nivel_id} concluído",
        ],
        cwd=REPO, capture_output=True,
    )


class Handler(BaseHTTPRequestHandler):
    def _send(self, body: str, content_type: str = "text/plain; charset=utf-8",
              status: int = 200) -> None:
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _pasta_nivel(self, nivel_id: str) -> Path | None:
        pasta = NIVEIS_DIR / nivel_id
        return pasta if pasta.is_dir() else None

    def do_GET(self) -> None:
        if self.path == "/":
            self._send((BASE / "index.html").read_text(encoding="utf-8"),
                       "text/html; charset=utf-8")
            return

        if self.path == "/niveis":
            prog = carregar_progresso()
            data = [{
                "id": n["id"],
                "titulo": n["titulo"],
                "resumo": n["resumo"],
                "desbloqueado": LIBERAR_TODOS or n["id"] <= prog["desbloqueado"],
                "completo": n["id"] in prog["completos"],
            } for n in carregar_niveis()]
            self._send(json.dumps(data, ensure_ascii=False),
                       "application/json; charset=utf-8")
            return

        parts = self.path.strip("/").split("/")
        if len(parts) == 3 and parts[0] == "nivel" and parts[2] in ("referencia", "solucao"):
            pasta = self._pasta_nivel(parts[1])
            arquivo = pasta / f"{parts[2]}.py" if pasta else None
            if arquivo and arquivo.exists():
                self._send(arquivo.read_text(encoding="utf-8"))
            else:
                self._send("não encontrado", status=404)
            return

        self._send("não encontrado", status=404)

    def do_POST(self) -> None:
        parts = self.path.strip("/").split("/")
        if len(parts) == 3 and parts[0] == "nivel" and parts[2] in ("save", "run"):
            nivel_id = int(parts[1])
            pasta = self._pasta_nivel(parts[1])
            if not pasta:
                self._send("nível não existe", status=404)
                return

            prog = carregar_progresso()
            if not LIBERAR_TODOS and nivel_id > prog["desbloqueado"]:
                self._send(f"Nível {nivel_id} bloqueado — complete o nível anterior.",
                           status=403)
                return

            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length) or b"{}")
            (pasta / "solucao.py").write_text(body["code"], encoding="utf-8")

            if parts[2] == "save":
                self._send(f"salvo em niveis/{nivel_id}/solucao.py")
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
                if nivel_id not in prog["completos"]:
                    prog["completos"].append(nivel_id)
                prog["desbloqueado"] = max(prog["desbloqueado"], nivel_id + 1)
                salvar_progresso(prog)
                commit_solucao(pasta, nivel_id)
                saida += "\ncommit registrado no histórico."
            self._send(saida)
            return

        self._send("não encontrado", status=404)

    def log_message(self, *args) -> None:
        pass


if __name__ == "__main__":
    print(f"Ambiente de exercícios em http://localhost:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
