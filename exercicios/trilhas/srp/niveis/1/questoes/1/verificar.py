"""Verifica o nível 1: estado e impressão não podem morar na mesma classe."""

import ast
import subprocess
import sys
import tempfile
from pathlib import Path

SRC = Path(__file__).parent / "solucao.py"


def _tem_estado(classe: ast.ClassDef) -> bool:
    return any(
        isinstance(n, ast.Attribute)
        and isinstance(n.value, ast.Name)
        and n.value.id == "self"
        and isinstance(n.ctx, ast.Store)
        for n in ast.walk(classe)
    )


def _chama_print(classe: ast.ClassDef) -> bool:
    return any(
        isinstance(n, ast.Call)
        and isinstance(n.func, ast.Name)
        and n.func.id == "print"
        for n in ast.walk(classe)
    )


def main() -> None:
    src = SRC.read_text(encoding="utf-8")
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        print(f"[ERRO] seu código não compila: {e}")
        return

    classes = [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
    falhas = []

    nomes = ", ".join(c.name for c in classes) or "nenhuma"
    print(f"[info] {len(classes)} classe(s): {nomes}")
    if len(classes) < 2:
        falhas.append("divida em pelo menos 2 classes: uma pros dados, outra pra imprimir")

    for cls in classes:
        if _tem_estado(cls) and _chama_print(cls):
            falhas.append(f"classe '{cls.name}' guarda estado e imprime — separe os papéis")

    with tempfile.TemporaryDirectory() as tmp:
        result = subprocess.run(
            [sys.executable, str(SRC)],
            capture_output=True, text=True, timeout=10, cwd=tmp,
        )

    if result.returncode != 0:
        falhas.append(f"o arquivo falhou ao executar:\n{result.stderr.strip()}")
    elif "2h00" not in result.stdout:
        falhas.append("a demo precisa imprimir o resumo contendo '2h00'")

    print()
    if falhas:
        print("Ainda não passou:")
        for f in falhas:
            print(f"  - {f}")
    else:
        print("PASSOU! Lógica e impressão separadas.")
        print("Questão concluída — avance para a próxima na barra acima.")


if __name__ == "__main__":
    main()
