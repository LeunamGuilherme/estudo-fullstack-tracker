# Nível 3 — evoluir código limpo SEM misturar responsabilidades
#
# O código abaixo já está refatorado. Adicione sem bagunçar:
#   1. no relatório: contagem ("4 contatos") + lista EM ORDEM
#      ALFABÉTICA
#   2. salvar "resumo.txt" contendo a contagem (4)
#
# Pense: contar/ordenar é responsabilidade de quem? E escrever o
# arquivo, de quem? Talvez precise de classe(s) nova(s).
#
# O verificador exige:
#   1. código roda e imprime a agenda
#   2. saída contém "4" (contagem) e "ana" aparece ANTES de "caio"
#   3. resumo.txt é criado com "4" dentro
#   4. nenhuma classe mistura arquivo/JSON com print

import json
from pathlib import Path


class Contato:
    def __init__(self, nome, fone):
        self.nome = nome
        self.fone = fone


class AgendaArquivo:
    def __init__(self, arquivo):
        self.arquivo = arquivo

    def carregar(self):
        if not Path(self.arquivo).exists():
            return []
        raw = json.loads(Path(self.arquivo).read_text(encoding="utf-8"))
        return [Contato(c["nome"], c["fone"]) for c in raw["contatos"]]

    def salvar(self, contatos):
        raw = {"contatos": [{"nome": c.nome, "fone": c.fone} for c in contatos]}
        Path(self.arquivo).write_text(
            json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")


class TelaAgenda:
    def imprimir(self, contatos):
        print("=== AGENDA ===")
        for c in contatos:
            print(f"{c.nome} — {c.fone}")


if __name__ == "__main__":
    arq = AgendaArquivo("agenda.json")
    contatos = [
        Contato("caio", "55-5555"),
        Contato("ana", "11-1111"),
        Contato("duda", "66-6666"),
        Contato("bia", "22-2222"),
    ]
    arq.salvar(contatos)
    TelaAgenda().imprimir(contatos)
