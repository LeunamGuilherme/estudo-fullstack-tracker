"""Servidor local do ambiente de exercícios.

Rode:  python exercicios/server.py
Abra:  http://localhost:8000
"""

import json
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = Path(__file__).parent
EXERCICIO = BASE / "srp"
PORT = 8000


class Handler(BaseHTTPRequestHandler):
    def _send(self, body: str, content_type: str = "text/plain; charset=utf-8",
              status: int = 200) -> None:
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        if self.path == "/":
            self._send((BASE / "index.html").read_text(encoding="utf-8"),
                       "text/html; charset=utf-8")
        elif self.path == "/referencia":
            self._send((EXERCICIO / "god_class.py").read_text(encoding="utf-8"))
        elif self.path == "/solucao":
            self._send((EXERCICIO / "solucao.py").read_text(encoding="utf-8"))
        else:
            self._send("não encontrado", status=404)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length) or b"{}")

        if self.path == "/save":
            (EXERCICIO / "solucao.py").write_text(body["code"], encoding="utf-8")
            self._send("salvo em exercicios/srp/solucao.py")
        elif self.path == "/run":
            (EXERCICIO / "solucao.py").write_text(body["code"], encoding="utf-8")
            try:
                result = subprocess.run(
                    [sys.executable, str(EXERCICIO / "verificar.py")],
                    capture_output=True, text=True, timeout=20, cwd=EXERCICIO,
                )
                self._send(result.stdout + result.stderr)
            except subprocess.TimeoutExpired:
                self._send("tempo esgotado — seu código travou?")
        else:
            self._send("não encontrado", status=404)

    def log_message(self, *args) -> None:
        pass


if __name__ == "__main__":
    print(f"Ambiente de exercícios em http://localhost:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
