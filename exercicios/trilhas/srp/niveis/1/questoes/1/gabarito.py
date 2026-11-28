# GABARITO — Contador de horas
#
# O que mudou em relação à god class:
#   - ContadorDeHoras PERDEU o método resumo() (que tinha print).
#     Agora ela só cuida dos dados: guardar e somar minutos.
#     Se o formato da exibição mudar um dia, ela não é tocada.
#   - Relatorio é NOVA: recebe o total já pronto e só imprime.
#     Ela não sabe nem que existem "sessões" — é só apresentação.
#
# Repare no fluxo da demo lá embaixo: quem conecta as classes é
# o código de uso (if __name__), não uma classe chamando a outra.


class ContadorDeHoras:
    def __init__(self):
        self.minutos = 0

    def adicionar(self, minutos):
        self.minutos += minutos

    def total(self):
        # expõe o valor sem imprimir — quem chama decide o que
        # fazer com ele (tela, arquivo, API...)
        return self.minutos


class Relatorio:
    def imprimir(self, total_minutos):
        # recebe um número, não a classe inteira — quanto menos
        # ela souber sobre os dados, melhor
        horas, resto = divmod(total_minutos, 60)
        print(f"Total estudado: {horas}h{resto:02d}")


if __name__ == "__main__":
    c = ContadorDeHoras()
    c.adicionar(60)
    c.adicionar(30)
    c.adicionar(30)
    # aqui a "montagem": contador produz o dado, relatório exibe
    Relatorio().imprimir(c.total())
