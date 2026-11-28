# Nível 3 — evoluir código limpo SEM misturar responsabilidades
#
# O código abaixo já está refatorado. Adicione sem bagunçar:
#   1. no relatório: média de minutos + tema com mais minutos
#   2. salvar "resumo.txt" contendo o total (120)
#
# Pense: média/máximo é responsabilidade de quem? E escrever o
# arquivo, de quem? Talvez precise de classe(s) nova(s).
#
# O verificador exige:
#   1. código roda e imprime relatório com o total "120"
#   2. saída contém a média (procure por "media"/"média")
#   3. resumo.txt é criado com "120" dentro
#   4. nenhuma classe mistura arquivo/JSON com print

import json
from pathlib import Path


class Sessao:
    def __init__(self, tema, minutos):
        self.tema = tema
        self.minutos = minutos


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


class Relatorio:
    def imprimir(self, sessoes):
        total = sum(s.minutos for s in sessoes)
        print(f"Sessões: {len(sessoes)}")
        print(f"Total: {total} min")
        for s in sessoes:
            print(f"  - {s.tema}: {s.minutos} min")


if __name__ == "__main__":
    repo = RepositorioJson("demo.json")
    sessoes = [Sessao("POO", 45), Sessao("SOLID", 30), Sessao("Testes", 45)]
    repo.salvar(sessoes)
    Relatorio().imprimir(sessoes)
