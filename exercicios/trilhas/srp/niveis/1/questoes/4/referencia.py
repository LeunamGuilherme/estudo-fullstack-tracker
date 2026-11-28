# O placar guarda os pontos E imprime o resultado — 2 papéis em 1.

class Placar:
    def __init__(self):
        self.pontos = {}

    def marcar(self, jogador, pontos):
        self.pontos[jogador] = self.pontos.get(jogador, 0) + pontos

    def imprimir(self):
        print("=== PLACAR ===")
        for jogador, pts in self.pontos.items():
            print(f"{jogador}: {pts} pts")
        print(f"total: {sum(self.pontos.values())}")


if __name__ == "__main__":
    p = Placar()
    p.marcar("ana", 10)
    p.marcar("ana", 5)
    p.marcar("leo", 8)
    p.imprimir()
