# Questão — Placar de jogo
#
# A classe do painel esquerdo guarda os pontos E imprime o placar.
# Separe em 2 classes: uma guarda e soma, outra só imprime.
#
# Sugestão:
#   - Placar    -> guarda pontos por jogador e devolve o total (sem print)
#   - TelaFinal -> recebe o placar e imprime formatado
#
# A demo abaixo precisa imprimir o placar com o total 23.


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
