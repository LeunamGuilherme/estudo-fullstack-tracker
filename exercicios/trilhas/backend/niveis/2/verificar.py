"""Verifica o nível 2: CRUD completo de /tarefas com validação e 404s."""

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
        return

    falhas = []

    def check(cond, desc):
        if not cond:
            falhas.append(desc)

    # fluxo feliz: criar -> listar -> atualizar -> deletar
    r = client.post("/tarefas", json={"titulo": "estudar Flask"})
    check(r.status_code == 201, f"POST /tarefas retornou {r.status_code}, esperava 201")
    criada = r.get_json() or {}
    tid = criada.get("id")
    check(isinstance(tid, int), f"POST deveria retornar a tarefa com 'id', veio {criada!r}")

    r = client.get("/tarefas")
    dados = r.get_json() or {}
    check(isinstance(dados.get("tarefas"), list) and len(dados["tarefas"]) >= 1,
          f"GET /tarefas deveria listar a tarefa criada, veio {dados!r}")

    if isinstance(tid, int):
        r = client.put(f"/tarefas/{tid}", json={"titulo": "estudar APIs"})
        check(r.status_code == 200, f"PUT /tarefas/{tid} retornou {r.status_code}")
        atualizada = r.get_json() or {}
        check(atualizada.get("titulo") == "estudar APIs",
              f"PUT deveria atualizar o título, veio {atualizada!r}")

    # validação e erros
    r = client.post("/tarefas", json={})
    check(r.status_code == 400, f"POST sem 'titulo' retornou {r.status_code}, esperava 400")
    check(isinstance((r.get_json() or {}).get("erro"), str),
          "erro 400 deve devolver JSON com campo 'erro' e mensagem clara")

    r = client.put("/tarefas/99999", json={"titulo": "x"})
    check(r.status_code == 404, f"PUT id inexistente retornou {r.status_code}, esperava 404")

    r = client.delete("/tarefas/99999")
    check(r.status_code == 404, f"DELETE id inexistente retornou {r.status_code}, esperava 404")

    if isinstance(tid, int):
        r = client.delete(f"/tarefas/{tid}")
        check(r.status_code in (200, 204),
              f"DELETE /tarefas/{tid} retornou {r.status_code}")

    total = 9
    print(f"[info] {total - len(falhas)}/{total} checagens passaram")
    print()
    if falhas:
        print("Ainda não passou:")
        for f in falhas:
            print(f"  - {f}")
    else:
        print("PASSOU! CRUD com validação funcionando de ponta a ponta.")
        print("Próximo: nível 3 — cadastro e login com JWT.")


if __name__ == "__main__":
    main()
