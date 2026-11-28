# Questão — Agenda de contatos
#
# A god class do painel esquerdo faz 3 coisas: guarda contatos,
# salva/carrega JSON e imprime a lista. Divida em classes com
# uma responsabilidade cada.
#
# Sugestão:
#   - Agenda        -> guarda os contatos (sem arquivo, sem print)
#   - AgendaArquivo -> salva e carrega o JSON
#   - TelaAgenda    -> recebe a lista e imprime formatado
#
# A demo abaixo precisa imprimir a lista com "3 contato(s)".


import json


class Agenda:
    def __init__(self):
        self.contatos = []
        self.arquivo = "agenda.json"

    def adicionar(self, nome, fone):
        if not nome:
            print("nome não pode ser vazio")
            return
        self.contatos.append({"nome": nome, "fone": fone})

    def salvar(self):
        with open(self.arquivo, "w", encoding="utf-8") as f:
            json.dump(self.contatos, f)

    def carregar(self):
        try:
            with open(self.arquivo, encoding="utf-8") as f:
                self.contatos = json.load(f)
        except FileNotFoundError:
            pass

    def imprimir(self):
        print("=== AGENDA ===")
        for c in self.contatos:
            print(f"{c['nome']} — {c['fone']}")
        print(f"{len(self.contatos)} contato(s) salvos")


if __name__ == "__main__":
    agenda = Agenda()
    agenda.adicionar("ana", "1111-1111")
    agenda.adicionar("bia", "2222-2222")
    agenda.adicionar("caio", "3333-3333")
    agenda.salvar()
    agenda.imprimir()
