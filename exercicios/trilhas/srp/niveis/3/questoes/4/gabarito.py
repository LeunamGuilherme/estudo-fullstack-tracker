# GABARITO — Finanças limpas (evoluir código limpo)
#
# Transacao        -> dados de uma transação (inalterada)
# Financas         -> NOVA: lógica (saldo, maior gasto)
# FinancasArquivo  -> arquivo (ganhou salvar_resumo)
# Extrato          -> só imprime (recebe os números prontos)

import json
from pathlib import Path


class Transacao:
    def __init__(self, descricao, valor):
        self.descricao = descricao
        self.valor = valor


class Financas:
    def __init__(self, transacoes):
        self.transacoes = transacoes

    def saldo(self):
        return sum(t.valor for t in self.transacoes)

    def maior_gasto(self):
        return min(self.transacoes, key=lambda t: t.valor)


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

    def salvar_resumo(self, texto):
        Path("resumo.txt").write_text(texto, encoding="utf-8")


class Extrato:
    def imprimir(self, transacoes, fin):
        print("=== EXTRATO ===")
        for t in transacoes:
            print(f"{t.descricao}: {t.valor:+.2f}")
        mg = fin.maior_gasto()
        print(f"saldo: {fin.saldo():.2f}")
        print(f"maior gasto: {mg.descricao} ({mg.valor:+.2f})")


if __name__ == "__main__":
    arq = FinancasArquivo("financas.json")
    transacoes = [
        Transacao("salário", 800),
        Transacao("mercado", -300),
        Transacao("farmácia", -50),
    ]
    arq.salvar(transacoes)
    fin = Financas(transacoes)
    Extrato().imprimir(transacoes, fin)
    arq.salvar_resumo(f"saldo: {fin.saldo():.2f}")
