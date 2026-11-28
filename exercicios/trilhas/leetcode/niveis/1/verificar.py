"""Verifica o nível 1 (FizzBuzz): importa solucao.py e roda casos de teste."""

import importlib.util
import sys
from pathlib import Path

SRC = Path(__file__).parent / "solucao.py"

TESTES = [
    (1, [1]),
    (3, [1, 2, "Fizz"]),
    (5, [1, 2, "Fizz", 4, "Buzz"]),
    (15, [1, 2, "Fizz", 4, "Buzz", "Fizz", 7, 8, "Fizz", "Buzz",
          11, "Fizz", 13, 14, "FizzBuzz"]),
]


def main() -> None:
    spec = importlib.util.spec_from_file_location("solucao", SRC)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
        fn = mod.fizzbuzz
    except Exception as e:
        print(f"[ERRO] não consegui importar/chamar sua solução: {e}")
        return

    falhas = []
    for n, esperado in TESTES:
        try:
            got = fn(n)
        except Exception as e:
            falhas.append(f"fizzbuzz({n}) lançou exceção: {e}")
            continue
        if got != esperado:
            falhas.append(f"fizzbuzz({n})\n    esperado: {esperado}\n    recebido: {got}")

    print(f"[info] {len(TESTES) - len(falhas)}/{len(TESTES)} casos passaram")
    print()
    if falhas:
        print("Ainda não passou:")
        for f in falhas:
            print(f"  - {f}")
    else:
        print("PASSOU! FizzBuzz dominado.")
        print("Próximo: nível 2 — Two Sum.")


if __name__ == "__main__":
    main()
