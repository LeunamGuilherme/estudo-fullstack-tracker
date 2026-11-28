"""Verifica o nível 1: app Flask com GET /ping e GET /tarefas."""

import importlib.util
import sys
from pathlib import Path

SRC = Path(__file__).parent / "solucao.py"


def main() -> None:
    spec = importlib.util.spec_from_file_location("solucao", SRC)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
        client = mod.app.test_client()
    except Exception as e:
        print(f"[ERRO] não consegui carregar seu app: {e}")
        print("Dica: o arquivo precisa definir `app = Flask(__name__)` e as rotas.")
        return

    falhas = []

    r = client.get("/ping")
    if r.status_code != 200:
        falhas.append(f"GET /ping retornou {r.status_code}, esperava 200")
    elif r.get_json() != {"status": "ok"}:
        falhas.append(f"GET /ping respondeu {r.get_json()!r}, "
                      "esperava {\"status\": \"ok\"}")

    r = client.get("/tarefas")
    if r.status_code != 200:
        falhas.append(f"GET /tarefas retornou {r.status_code}, esperava 200")
    else:
        dados = r.get_json()
        if not isinstance(dados, dict) or not isinstance(dados.get("tarefas"), list):
            falhas.append(f"GET /tarefas respondeu {dados!r}, "
                          "esperava {\"tarefas\": [...]}")

    total = 2
    print(f"[info] {total - len(falhas)}/{total} checagens passaram")
    print()
    if falhas:
        print("Ainda não passou:")
        for f in falhas:
            print(f"  - {f}")
    else:
        print("PASSOU! Sua primeira API está de pé.")
        print("Próximo: nível 2 — CRUD completo com validação.")


if __name__ == "__main__":
    main()
