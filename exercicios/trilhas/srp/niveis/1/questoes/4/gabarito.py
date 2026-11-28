# GABARITO — Placar de jogo
#
# O que mudou em relação à god class:
#   - Placar PERDEU o imprimir(). Agora é só a regra do jogo:
#     o dicionário jogador -> pontos.
#   - TelaFinal é NOVA: recebe o placar e apresenta o resultado.
#
# Bônus da separação: o Placar guarda o dicionário "cru", então
# daria pra ter outra tela (ranking, gráfico) sem mexer nele.


class Placar:
    def __init__(self):
        self.pontos = {}

    def marcar(self, jogador, pontos):
        # dict.get com padrão 0: soma se já existe, cria se não
        self.pontos[jogador] = self.pontos.get(jogador, 0) + pontos

    def total(self):
        return sum(self.pontos.values())


class TelaFinal:
    def imprimir(self, placar):
        # só apresentação — itera o placar e mostra bonitinho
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
