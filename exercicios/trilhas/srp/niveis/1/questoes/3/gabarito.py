# GABARITO — Carrinho de compras
#
# O que mudou em relação à god class:
#   - Carrinho PERDEU o imprimir(). Agora é só o "estado" da
#     compra: itens e o total.
#   - Recibo é NOVA: formata e imprime a saída.
#
# Repare: o carrinho poderia ser usado por uma loja web, um app,
# um caixa — nenhum deles precisaria mudar a classe. O Recibo é
# a única parte ligada ao console.


class Carrinho:
    def __init__(self):
        self.itens = []

    def adicionar(self, nome, preco):
        self.itens.append((nome, preco))

    def total(self):
        # regra de negócio junto dos dados — sem print
        return sum(preco for _, preco in self.itens)


class Recibo:
    def imprimir(self, carrinho):
        # só formatação: o "R$" e o layout do recibo são
        # responsabilidade dela — se mudar o formato, só ela muda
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
