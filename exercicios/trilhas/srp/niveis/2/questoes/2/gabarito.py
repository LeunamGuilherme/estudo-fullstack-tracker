# GABARITO — Agenda de contatos
#
# Agenda        -> só os dados dos contatos
# AgendaArquivo -> só salva/carrega do JSON
# TelaAgenda    -> só imprime

import json


class Agenda:
    def __init__(self):
        self.contatos = []

    def adicionar(self, nome, fone):
        if not nome:
            return False
        self.contatos.append({"nome": nome, "fone": fone})
        return True


class AgendaArquivo:
    def __init__(self, arquivo):
        self.arquivo = arquivo

    def salvar(self, contatos):
        with open(self.arquivo, "w", encoding="utf-8") as f:
            json.dump(contatos, f)

    def carregar(self):
        try:
            with open(self.arquivo, encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            return []


class TelaAgenda:
    def imprimir(self, contatos):
        print("=== AGENDA ===")
        for c in contatos:
            print(f"{c['nome']} — {c['fone']}")
        print(f"{len(contatos)} contato(s) salvos")


if __name__ == "__main__":
    agenda = Agenda()
    agenda.adicionar("ana", "1111-1111")
    agenda.adicionar("bia", "2222-2222")
    agenda.adicionar("caio", "3333-3333")
    AgendaArquivo("agenda.json").salvar(agenda.contatos)
    TelaAgenda().imprimir(agenda.contatos)
