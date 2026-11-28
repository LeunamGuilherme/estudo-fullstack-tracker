class ContadorDeHoras:
    """Mistura 2 coisas: acumular minutos E imprimir o resumo."""

    def __init__(self):
        self.minutos = 0

    def adicionar(self, minutos):
        self.minutos += minutos

    def resumo(self):
        horas, resto = divmod(self.minutos, 60)
        print(f"Total estudado: {horas}h{resto:02d}")


if __name__ == "__main__":
    c = ContadorDeHoras()
    c.adicionar(60)
    c.adicionar(30)
    c.adicionar(30)
    c.resumo()
