# GABARITO — Boletim escolar
#
# BoletimEscolar só guarda notas e calcula a média (dados).
# Relatorio só imprime (tela).


class BoletimEscolar:
    def __init__(self):
        self.notas = []

    def adicionar(self, nota):
        self.notas.append(nota)

    def media(self):
        return sum(self.notas) / len(self.notas)


class Relatorio:
    def imprimir(self, boletim):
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
