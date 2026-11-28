"""Nível 3 — evoluir código limpo SEM misturar responsabilidades.

Base já refatorada de um controle financeiro. Sua missão é
ADICIONAR duas features sem recriar a god class:

  1. O extrato também mostra o saldo final (450.00) e qual foi o
     maior gasto (o valor mais negativo — "mercado")
  2. Além de imprimir, salvar "resumo.txt" contendo o saldo.

Cuidado: colocar open() dentro da classe que imprime recria o
problema. Decida em QUAL classe cada parte nova pertence — ou se
precisa de uma classe nova.
"""

import json
from pathlib import Path


class Transacao:
    def __init__(self, descricao, valor):
        self.descricao = descricao
        self.valor = valor


class FinancasArquivo:
    def __init__(self, arquivo):
        self.arquivo = arquivo

    def carregar(self):
        if not Path(self.arquivo).exists():
            return []
        raw = json.loads(Path(self.arquivo).read_text(encoding="utf-8"))
        return [
            Transacao(t["descricao"], t["valor"])
            for t in raw["transacoes"]
        ]

    def salvar(self, transacoes):
        raw = {"transacoes": [
            {"descricao": t.descricao, "valor": t.valor}
            for t in transacoes
        ]}
        Path(self.arquivo).write_text(
            json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")


class Extrato:
    def imprimir(self, transacoes):
        print("=== EXTRATO ===")
        for t in transacoes:
            print(f"{t.descricao}: {t.valor:+.2f}")


if __name__ == "__main__":
    arq = FinancasArquivo("financas.json")
    transacoes = [
        Transacao("salário", 800),
        Transacao("mercado", -300),
        Transacao("farmácia", -50),
    ]
    arq.salvar(transacoes)
    Extrato().imprimir(transacoes)
