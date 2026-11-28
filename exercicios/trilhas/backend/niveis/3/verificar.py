"""Verifica o nível 3: cadastro + login JWT + rota protegida."""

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

    r = client.post("/cadastro", json={"usuario": "gui", "senha": "123"})
    check(r.status_code == 201, f"POST /cadastro retornou {r.status_code}, esperava 201")

    r = client.post("/cadastro", json={"usuario": "gui", "senha": "123"})
    check(r.status_code == 400,
          f"cadastro duplicado retornou {r.status_code}, esperava 400")

    r = client.post("/login", json={"usuario": "gui", "senha": "errada"})
    check(r.status_code == 401, f"login com senha errada retornou {r.status_code}, esperava 401")

    r = client.post("/login", json={"usuario": "gui", "senha": "123"})
    check(r.status_code == 200, f"login correto retornou {r.status_code}, esperava 200")
    token = (r.get_json() or {}).get("token", "")
    check(isinstance(token, str) and token.count(".") == 2,
          f"o token não parece um JWT (3 partes separadas por '.'): {token!r}")

    r = client.get("/perfil")
    check(r.status_code == 401, f"GET /perfil sem token retornou {r.status_code}, esperava 401")

    if isinstance(token, str) and token.count(".") == 2:
        r = client.get("/perfil", headers={"Authorization": f"Bearer {token}"})
        check(r.status_code == 200,
              f"GET /perfil com token válido retornou {r.status_code}, esperava 200")
        check((r.get_json() or {}).get("usuario") == "gui",
              f"/perfil deveria identificar o usuário 'gui', veio {r.get_json()!r}")

        r = client.get("/perfil",
                       headers={"Authorization": f"Bearer {token}adulterado"})
        check(r.status_code == 401,
              f"GET /perfil com token adulterado retornou {r.status_code}, esperava 401")

    total = 8
    print(f"[info] {total - len(falhas)}/{total} checagens passaram")
    print()
    if falhas:
        print("Ainda não passou:")
        for f in falhas:
            print(f"  - {f}")
    else:
        print("PASSOU! Cadastro + login JWT + rota protegida.")
        print("Você cobriu o essencial do módulo de framework back-end.")


if __name__ == "__main__":
    main()
