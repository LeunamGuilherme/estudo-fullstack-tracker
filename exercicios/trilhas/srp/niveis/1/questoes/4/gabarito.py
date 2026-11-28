# GABARITO — Placar de jogo
#
# Placar só guarda pontos e soma (dados).
# TelaFinal só imprime (tela).


class Placar:
    def __init__(self):
        self.pontos = {}

    def marcar(self, jogador, pontos):
        self.pontos[jogador] = self.pontos.get(jogador, 0) + pontos

    def total(self):
        return sum(self.pontos.values())


class TelaFinal:
    def imprimir(self, placar):
        print("=== PLACAR ===")
        for jogador, pts in placar.pontos.items():
            print(f"{jogador}: {pts} pts")
        print(f"total: {placar.total()}")


if __name__ == "__main__":
    p = Placar()
    p.marcar("ana", 10)
    p.marcar("ana", 5)
    p.marcar("leo", 8)
    TelaFinal().imprimir(p)
