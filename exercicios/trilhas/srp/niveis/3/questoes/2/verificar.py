"""Verifica: features novas sem misturar responsabilidades."""

import ast
import subprocess
import sys
import tempfile
from pathlib import Path

SRC = Path(__file__).parent / "solucao.py"

DISCO = {"open", "dump", "load", "write_text", "read_text", "write", "read"}
SAIDA = {"print", "input"}


def _nomes_chamados(classe: ast.ClassDef) -> set[str]:
    nomes = set()
    for node in ast.walk(classe):
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name):
                nomes.add(func.id)
            elif isinstance(func, ast.Attribute):
                nomes.add(func.attr)
    return nomes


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
    if len(classes) < 3:
        falhas.append("mantenha pelo menos as 3 classes da base (ou crie mais)")

    for cls in classes:
        chamadas = _nomes_chamados(cls)
        papeis = []
        if chamadas & DISCO:
            papeis.append("arquivo/JSON")
        if chamadas & SAIDA:
            papeis.append("entrada/saída")
        if len(papeis) >= 2:
            falhas.append(f"classe '{cls.name}' mistura {' + '.join(papeis)} — recriou o problema")

    with tempfile.TemporaryDirectory() as tmp:
        result = subprocess.run(
            [sys.executable, str(SRC)],
            capture_output=True, text=True, timeout=10, cwd=tmp,
        )
        resumo = Path(tmp) / "resumo.txt"

        if result.returncode != 0:
            falhas.append(f"o arquivo falhou ao executar:\n{result.stderr.strip()}")
        else:
            out = result.stdout.lower()
            if "4" not in out:
                falhas.append("a saída precisa mostrar a contagem '4' de contatos")
            if "ana" not in out or "caio" not in out:
                falhas.append("a saída precisa listar os contatos")
            elif out.find("ana") > out.find("caio"):
                falhas.append("a lista precisa estar em ordem alfabética ('ana' antes de 'caio')")
            if not resumo.exists() or "4" not in resumo.read_text(encoding="utf-8"):
                falhas.append("resumo.txt precisa ser criado contendo a contagem '4'")

    print()
    if falhas:
        print("Ainda não passou:")
        for f in falhas:
            print(f"  - {f}")
    else:
        print("PASSOU! Agenda evoluída mantendo cada classe com um papel.")


if __name__ == "__main__":
    main()
