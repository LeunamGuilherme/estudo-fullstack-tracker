"""Verifica a refatoração SRP: roda solucao.py e analisa as classes via AST."""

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
    if len(classes) < 2:
        falhas.append("divida em pelo menos 2-3 classes com uma responsabilidade cada")

    for cls in classes:
        chamadas = _nomes_chamados(cls)
        papeis = []
        if chamadas & DISCO:
            papeis.append("arquivo/JSON")
        if chamadas & SAIDA:
            papeis.append("entrada/saída")
        if len(papeis) >= 2:
            falhas.append(f"classe '{cls.name}' ainda mistura {' + '.join(papeis)}")

    with tempfile.TemporaryDirectory() as tmp:
        result = subprocess.run(
            [sys.executable, str(SRC)],
            capture_output=True, text=True, timeout=10, cwd=tmp,
        )

    if result.returncode != 0:
        falhas.append(f"o arquivo falhou ao executar:\n{result.stderr.strip()}")
    elif "120" not in result.stdout:
        falhas.append("a demo precisa imprimir o relatório contendo o total '120'")

    print()
    if falhas:
        print("Ainda não passou:")
        for f in falhas:
            print(f"  - {f}")
    else:
        print("PASSOU! SRP aplicado: cada classe tem uma responsabilidade só.")
        print("Questão concluída — avance para a próxima na barra acima.")


if __name__ == "__main__":
    main()
