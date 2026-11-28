# Questão — Controle financeiro
#
# A god class do painel esquerdo faz 3 coisas: guarda transações,
# salva/carrega JSON e imprime o extrato. Divida em classes com
# uma responsabilidade cada.
#
# Sugestão:
#   - Financas        -> guarda as transações (sem arquivo, sem print)
#   - FinancasArquivo -> salva e carrega o JSON
#   - Extrato         -> recebe a lista e imprime formatado
#
# A demo abaixo precisa imprimir o extrato com o saldo "50.00".


import json


class Financas:
    def __init__(self):
        self.transacoes = []
        self.arquivo = "financas.json"

    def registrar(self, descricao, valor):
        if valor == 0:
            print("valor não pode ser zero")
            return
        self.transacoes.append({"descricao": descricao, "valor": valor})

    def salvar(self):
        with open(self.arquivo, "w", encoding="utf-8") as f:
            json.dump(self.transacoes, f)

    def carregar(self):
        try:
            with open(self.arquivo, encoding="utf-8") as f:
                self.transacoes = json.load(f)
        except FileNotFoundError:
            pass

    def imprimir(self):
        print("=== EXTRATO ===")
        for t in self.transacoes:
            print(f"{t['descricao']}: {t['valor']:+.2f}")
        saldo = sum(t["valor"] for t in self.transacoes)
        print(f"saldo: {saldo:.2f}")


if __name__ == "__main__":
    f = Financas()
    f.registrar("salário", 100)
    f.registrar("mercado", -30)
    f.registrar("lanche", -20)
    f.salvar()
    f.imprimir()
