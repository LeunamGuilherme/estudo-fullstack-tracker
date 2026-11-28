# Nível 3 — evoluir código limpo SEM misturar responsabilidades
#
# O código abaixo já está refatorado. Adicione sem bagunçar:
#   1. no extrato: saldo final (450.00) + maior gasto (a
#      transação mais negativa — "mercado")
#   2. salvar "resumo.txt" contendo o saldo (450)
#
# Pense: saldo/maior gasto é responsabilidade de quem? E escrever
# o arquivo, de quem? Talvez precise de classe(s) nova(s).
#
# O verificador exige:
#   1. código roda e imprime o extrato
#   2. saída contém o saldo "450" e aponta o "maior" gasto
#   3. resumo.txt é criado com "450" dentro
#   4. nenhuma classe mistura arquivo/JSON com print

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
