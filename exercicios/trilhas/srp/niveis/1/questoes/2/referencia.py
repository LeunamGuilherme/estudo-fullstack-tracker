# Esta classe guarda as notas E imprime o boletim — 2 papéis em 1.

class BoletimEscolar:
    def __init__(self):
        self.notas = []

    def adicionar(self, nota):
        self.notas.append(nota)

    def media(self):
        return sum(self.notas) / len(self.notas)

    def imprimir(self):
        print("=== BOLETIM ===")
        for n in self.notas:
            print(f"nota: {n}")
        print(f"média: {self.media():.1f}")


if __name__ == "__main__":
    b = BoletimEscolar()
    b.adicionar(7)
    b.adicionar(9)
    b.adicionar(8.5)
    b.imprimir()
