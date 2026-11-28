# GABARITO — Controle financeiro
#
# Financas        -> só os dados das transações
# FinancasArquivo -> só salva/carrega do JSON
# Extrato         -> só imprime

import json


class Financas:
    def __init__(self):
        self.transacoes = []

    def registrar(self, descricao, valor):
        if valor == 0:
            return False
        self.transacoes.append({"descricao": descricao, "valor": valor})
        return True

    def saldo(self):
        return sum(t["valor"] for t in self.transacoes)


class FinancasArquivo:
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
