# Questão — Carrinho de compras
#
# A classe do painel esquerdo guarda os itens E imprime o recibo.
# Separe em 2 classes: uma guarda e calcula, outra só imprime.
#
# Sugestão:
#   - Carrinho -> guarda itens e calcula o total (sem print)
#   - Recibo   -> recebe o carrinho e imprime formatado
#
# A demo abaixo precisa imprimir o recibo com o total 19.50.


class Carrinho:
    def __init__(self):
        self.itens = []

    def adicionar(self, nome, preco):
        self.itens.append((nome, preco))

    def total(self):
        return sum(preco for _, preco in self.itens)

    def imprimir(self):
        print("=== RECIBO ===")
        for nome, preco in self.itens:
            print(f"{nome}: R$ {preco:.2f}")
        print(f"total: R$ {self.total():.2f}")


if __name__ == "__main__":
    c = Carrinho()
    c.adicionar("pão", 3.50)
    c.adicionar("leite", 4.00)
    c.adicionar("café", 12.00)
    c.imprimir()
