# Questão — Contador de horas
#
# A classe do painel esquerdo faz 2 coisas: guarda os minutos E
# imprime o resumo. Sua missão: criar 2 classes, uma pra cada papel.
#
# Sugestão:
#   - ContadorDeHoras -> só acumula minutos e devolve o total
#   - Relatorio       -> recebe o total e imprime formatado
#
# O verificador exige:
#   1. código roda sem erros
#   2. pelo menos 2 classes definidas
#   3. nenhuma classe guarda estado (self.algo) e imprime ao mesmo tempo
#   4. a demo imprime "2h00" (60 + 30 + 30 minutos)


class ContadorDeHoras:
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
