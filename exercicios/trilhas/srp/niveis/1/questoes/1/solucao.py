# GABARITO — Contador de horas
#
# ContadorDeHoras só guarda e calcula (dados).
# Relatorio só imprime (tela). Cada classe tem um papel.


class ContadorDeHoras:
    def __init__(self):
        self.minutos = 0

    def adicionar(self, minutos):
        self.minutos += minutos

    def total(self):
        return self.minutos


class Relatorio:
    def imprimir(self, total_minutos):
        horas, resto = divmod(total_minutos, 60)
        print(f"Total estudado: {horas}h{resto:02d}")


if __name__ == "__main__":
    c = ContadorDeHoras()
    c.adicionar(60)
    c.adicionar(30)
    c.adicionar(30)
    Relatorio().imprimir(c.total())
