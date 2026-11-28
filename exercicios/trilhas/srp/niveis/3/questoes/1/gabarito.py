# GABARITO — Registro de estudos (evoluir código limpo)
#
# Sessao          -> dados de uma sessão (inalterada)
# Estatisticas    -> NOVA: cálculos (média, tema top, total)
# RepositorioJson -> arquivo (ganhou salvar_resumo)
# Relatorio       -> só imprime (recebe os números prontos)

import json
from pathlib import Path


class Sessao:
    def __init__(self, tema, minutos):
        self.tema = tema
        self.minutos = minutos


class Estatisticas:
    def __init__(self, sessoes):
        self.sessoes = sessoes

    def total(self):
        return sum(s.minutos for s in self.sessoes)

    def media(self):
        return self.total() / len(self.sessoes)

    def tema_top(self):
        por_tema = {}
        for s in self.sessoes:
            por_tema[s.tema] = por_tema.get(s.tema, 0) + s.minutos
        return max(por_tema, key=por_tema.get)


class RepositorioJson:
    def __init__(self, arquivo):
        self.arquivo = arquivo

    def carregar(self):
        if not Path(self.arquivo).exists():
            return []
        raw = json.loads(Path(self.arquivo).read_text(encoding="utf-8"))
        return [Sessao(s["tema"], s["minutos"]) for s in raw["sessoes"]]

    def salvar(self, sessoes):
        raw = {"sessoes": [{"tema": s.tema, "minutos": s.minutos} for s in sessoes]}
        Path(self.arquivo).write_text(
            json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")

    def salvar_resumo(self, texto):
        Path("resumo.txt").write_text(texto, encoding="utf-8")


class Relatorio:
    def imprimir(self, sessoes, stats):
        print(f"Sessões: {len(sessoes)}")
        print(f"Total: {stats.total()} min")
        print(f"Média: {stats.media():.0f} min por sessão")
        print(f"Tema campeão: {stats.tema_top()}")
        for s in sessoes:
            print(f"  - {s.tema}: {s.minutos} min")


if __name__ == "__main__":
    repo = RepositorioJson("demo.json")
    sessoes = [Sessao("POO", 45), Sessao("SOLID", 30), Sessao("Testes", 45)]
    repo.salvar(sessoes)
    stats = Estatisticas(sessoes)
    Relatorio().imprimir(sessoes, stats)
    repo.salvar_resumo(f"Total: {stats.total()} min")
