"""Verifica o nível 2 (Two Sum): valida que os índices somam o target."""

import importlib.util
import sys
from pathlib import Path

SRC = Path(__file__).parent / "solucao.py"

TESTES = [
    ([2, 7, 11, 15], 9),
    ([3, 2, 4], 6),
    ([3, 3], 6),
    ([-1, -2, -3, -4, -5], -8),
    ([10, 20, 30, 40], 70),
]


def _valida(nums, target, resultado) -> str | None:
    """Retorna None se ok, senão a descrição do problema."""
    try:
        i, j = resultado
    except (TypeError, ValueError):
        return f"esperava uma tupla/lista de 2 índices, recebi {resultado!r}"
    if i == j:
        return f"usou o mesmo índice duas vezes: ({i}, {j})"
    try:
        soma = nums[i] + nums[j]
    except (IndexError, TypeError):
        return f"índices fora da lista: ({i}, {j}) em {nums}"
    if soma != target:
        return f"nums[{i}] + nums[{j}] == {soma}, não {target}"
    return None


def main() -> None:
    spec = importlib.util.spec_from_file_location("solucao", SRC)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
        fn = mod.two_sum
    except Exception as e:
        print(f"[ERRO] não consegui importar/chamar sua solução: {e}")
        return

    falhas = []
    for nums, target in TESTES:
        try:
            resultado = fn(nums, target)
        except Exception as e:
            falhas.append(f"two_sum({nums}, {target}) lançou exceção: {e}")
            continue
        erro = _valida(nums, target, resultado)
        if erro:
            falhas.append(f"two_sum({nums}, {target}) -> {erro}")

    print(f"[info] {len(TESTES) - len(falhas)}/{len(TESTES)} casos passaram")
    print()
    if falhas:
        print("Ainda não passou:")
        for f in falhas:
            print(f"  - {f}")
    else:
        print("PASSOU! E se fez com dict, você já pensou em O(n).")
        print("Próximo: nível 3 — parênteses válidos (sua primeira pilha).")


if __name__ == "__main__":
    main()
