# GABARITO — Boletim escolar
#
# O que mudou em relação à god class:
#   - BoletimEscolar PERDEU o imprimir(). Ficou só a lógica:
#     guardar notas e calcular a média.
#   - Relatorio é NOVA: recebe o boletim pronto e só imprime.
#
# Detalhe importante: aqui o Relatorio recebe o BOLETIM inteiro
# (não só a média) porque precisa listar cada nota. Mesmo assim,
# ele continua só lendo — nunca altera os dados.


class BoletimEscolar:
    def __init__(self):
        self.notas = []

    def adicionar(self, nota):
        self.notas.append(nota)

    def media(self):
        # o cálculo mora junto dos dados — é a responsabilidade
        # natural desta classe
        return sum(self.notas) / len(self.notas)


class Relatorio:
    def imprimir(self, boletim):
        # só LÊ boletim.notas e boletim.media() — nenhum self.x
        # guardando estado aqui, nenhuma regra de negócio
        print("=== BOLETIM ===")
        for n in boletim.notas:
            print(f"nota: {n}")
        print(f"média: {boletim.media():.1f}")


if __name__ == "__main__":
    b = BoletimEscolar()
    b.adicionar(7)
    b.adicionar(9)
    b.adicionar(8.5)
    Relatorio().imprimir(b)
