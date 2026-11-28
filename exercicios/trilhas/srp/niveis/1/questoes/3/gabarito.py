# GABARITO — Carrinho de compras
#
# Carrinho só guarda itens e calcula o total (dados).
# Recibo só imprime (tela).


class Carrinho:
    def __init__(self):
        self.itens = []

    def adicionar(self, nome, preco):
        self.itens.append((nome, preco))

    def total(self):
        return sum(preco for _, preco in self.itens)


class Recibo:
    def imprimir(self, carrinho):
        print("=== RECIBO ===")
        for nome, preco in carrinho.itens:
            print(f"{nome}: R$ {preco:.2f}")
        print(f"total: R$ {carrinho.total():.2f}")


if __name__ == "__main__":
    c = Carrinho()
    c.adicionar("pão", 3.50)
    c.adicionar("leite", 4.00)
    c.adicionar("café", 12.00)
    Recibo().imprimir(c)
