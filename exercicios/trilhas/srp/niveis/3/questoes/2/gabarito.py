# GABARITO — Agenda limpa (evoluir código limpo)
#
# Onde cada feature nova foi parar:
#
#   - Agenda (NOVA) -> a LÓGICA: contar e ordenar os contatos.
#     Ordenar dentro da TelaAgenda pareceria natural, mas aí ela
#     processaria E exibiria — dois papéis. Com a Agenda, a tela
#     só recebe a lista já ordenada.
#   - AgendaArquivo ganhou salvar_resumo() -> resumo.txt é
#     arquivo, mora na classe de arquivo.
#   - TelaAgenda mudou a assinatura: recebe (contatos, contagem).
#     Continua só formatando e imprimindo.

import json
from pathlib import Path


class Contato:
    def __init__(self, nome, fone):
        self.nome = nome
        self.fone = fone


class Agenda:
    # nova — a "regra" da agenda: quantos são, em que ordem vêm.
    # repara: nenhum print aqui dentro
    def __init__(self, contatos):
        self.contatos = contatos

    def contagem(self):
        return len(self.contatos)

    def ordenados(self):
        return sorted(self.contatos, key=lambda c: c.nome)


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

    def salvar_resumo(self, texto):
        # feature nova — papel antigo: mexer em arquivo
        Path("resumo.txt").write_text(texto, encoding="utf-8")


class TelaAgenda:
    # continua só apresentação — recebe a lista pronta e a contagem
    def imprimir(self, contatos, contagem):
        print("=== AGENDA ===")
        for c in contatos:
            print(f"{c.nome} — {c.fone}")
        print(f"{contagem} contatos")


if __name__ == "__main__":
    arq = AgendaArquivo("agenda.json")
    contatos = [
        Contato("caio", "55-5555"),
        Contato("ana", "11-1111"),
        Contato("duda", "66-6666"),
        Contato("bia", "22-2222"),
    ]
    arq.salvar(contatos)
    agenda = Agenda(contatos)
    # a tela recebe a lista JÁ ordenada — ela não decide ordem
    TelaAgenda().imprimir(agenda.ordenados(), agenda.contagem())
    arq.salvar_resumo(f"{agenda.contagem()} contatos")
