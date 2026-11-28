"""Nível 3 — evoluir código limpo SEM misturar responsabilidades.

Esta é uma base já refatorada (como uma solução do nível 2).
Sua missão é ADICIONAR duas features sem recriar a god class:

  1. O relatório impresso também mostra:
       - a média de minutos por sessão
       - o tema com mais minutos totais
  2. Além de imprimir, salvar "resumo.txt" contendo o total.

Cuidado: colocar open() dentro da classe que imprime recria o
problema. Decida em QUAL classe cada parte nova pertence — ou se
precisa de uma classe nova.
"""

import json
from pathlib import Path


class Sessao:
    def __init__(self, tema, minutos):
        self.tema = tema
        self.minutos = minutos


class RepositorioJson:
    def __init__(self, arquivo):
        self.arquivo = arquivo

    def carregar(self):
        if not Path(self.arquivo).exists():
            return []
        raw = json.loads(Path(self.arquivo).read_text(encoding="utf-8"))
        return [Sessao(s["tema"], s["minutos"]) for s in raw["sessoes"]]

    def salvar(self, sessoes):
        raw = {"sessoes": [{"tema": s.tema, "minutos": s.minutos} for s in sessoes]}
        Path(self.arquivo).write_text(
            json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")


class Relatorio:
    def imprimir(self, sessoes):
        total = sum(s.minutos for s in sessoes)
        print(f"Sessões: {len(sessoes)}")
        print(f"Total: {total} min")
        for s in sessoes:
            print(f"  - {s.tema}: {s.minutos} min")


if __name__ == "__main__":
    repo = RepositorioJson("demo.json")
    sessoes = [Sessao("POO", 45), Sessao("SOLID", 30), Sessao("Testes", 45)]
    repo.salvar(sessoes)
    Relatorio().imprimir(sessoes)
