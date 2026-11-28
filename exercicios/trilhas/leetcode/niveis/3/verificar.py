"""Verifica o nível 3 (parênteses válidos) com casos de teste."""

import importlib.util
import sys
from pathlib import Path

SRC = Path(__file__).parent / "solucao.py"

TESTES = [
    ("()", True),
    ("()[]{}", True),
    ("(]", False),
    ("([)]", False),
    ("{[]}", True),
    ("((", False),
    ("(((())))", True),
    ("", True),
    ("[{()}]", True),
    ("}}}", False),
    ("([{}])", True),
    (")(", False),
]


def main() -> None:
    spec = importlib.util.spec_from_file_location("solucao", SRC)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
        fn = mod.is_valid
    except Exception as e:
        print(f"[ERRO] não consegui importar/chamar sua solução: {e}")
        return

    falhas = []
    for s, esperado in TESTES:
        try:
            got = fn(s)
        except Exception as e:
            falhas.append(f"is_valid({s!r}) lançou exceção: {e}")
            continue
        if got is not esperado:
            falhas.append(f"is_valid({s!r}): esperado {esperado}, recebido {got!r}")

    print(f"[info] {len(TESTES) - len(falhas)}/{len(TESTES)} casos passaram")
    print()
    if falhas:
        print("Ainda não passou:")
        for f in falhas:
            print(f"  - {f}")
    else:
        print("PASSOU! Você usou uma pilha de verdade — estrutura de dados na veia.")
        print("Trilha de lógica concluída. Registre no tracker se quiser!")


if __name__ == "__main__":
    main()
