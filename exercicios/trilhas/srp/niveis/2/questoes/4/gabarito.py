# GABARITO — Controle financeiro
#
# A god class misturava dados + arquivo + tela. Divisão:
#   - Financas        -> DADOS: transações e o saldo.
#   - FinancasArquivo -> PERSISTÊNCIA: salvar/carregar JSON.
#   - Extrato         -> APRESENTAÇÃO: lista formatada + saldo.
#
# Detalhe: o Extrato chama financas.saldo() — a tela CONSULTA o
# dado, mas não calcula nada por conta própria. O cálculo mora
# na classe dos dados.

import json


class Financas:
    def __init__(self):
        self.transacoes = []

    def registrar(self, descricao, valor):
        if valor == 0:
            return False  # valida sem imprimir
        self.transacoes.append({"descricao": descricao, "valor": valor})
        return True

    def saldo(self):
        return sum(t["valor"] for t in self.transacoes)


class FinancasArquivo:
    # única classe que toca em arquivo
    def __init__(self, arquivo):
        self.arquivo = arquivo

    def salvar(self, transacoes):
        with open(self.arquivo, "w", encoding="utf-8") as f:
            json.dump(transacoes, f)

    def carregar(self):
        try:
            with open(self.arquivo, encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            return []


class Extrato:
    # única classe que toca em print
    def imprimir(self, financas):
        print("=== EXTRATO ===")
        for t in financas.transacoes:
            print(f"{t['descricao']}: {t['valor']:+.2f}")
        print(f"saldo: {financas.saldo():.2f}")


if __name__ == "__main__":
    f = Financas()
    f.registrar("salário", 100)
    f.registrar("mercado", -30)
    f.registrar("lanche", -20)
    FinancasArquivo("financas.json").salvar(f.transacoes)
    Extrato().imprimir(f)
