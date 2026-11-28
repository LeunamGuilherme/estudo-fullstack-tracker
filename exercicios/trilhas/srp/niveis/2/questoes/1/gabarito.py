# GABARITO — Sistema de estudos
#
# Estudos        -> só os dados das sessões e a validação
# EstudosArquivo -> só salva/carrega do JSON
# Relatorio      -> só imprime

import json
from pathlib import Path


class Estudos:
    def __init__(self):
        self.sessoes = []

    def adicionar(self, tema, minutos):
        if minutos <= 0:
            return False
        self.sessoes.append({"tema": tema, "minutos": minutos})
        return True

    def total(self):
        return sum(s["minutos"] for s in self.sessoes)


class EstudosArquivo:
    def __init__(self, arquivo):
        self.arquivo = arquivo

    def salvar(self, sessoes):
        raw = {"sessoes": sessoes}
        Path(self.arquivo).write_text(
            json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")

    def carregar(self):
        if not Path(self.arquivo).exists():
            return []
        raw = json.loads(Path(self.arquivo).read_text(encoding="utf-8"))
        return raw["sessoes"]


class Relatorio:
    def imprimir(self, estudos):
        total = estudos.total()
        print("===== RELATÓRIO =====")
        print(f"Sessões: {len(estudos.sessoes)}")
        print(f"Total: {total} min ({total // 60}h{total % 60:02d})")
        for s in estudos.sessoes:
            print(f"  - {s['tema']}: {s['minutos']} min")


if __name__ == "__main__":
    estudos = Estudos()
    estudos.adicionar("POO", 45)
    estudos.adicionar("SOLID", 30)
    estudos.adicionar("Testes", 45)
    EstudosArquivo("demo.json").salvar(estudos.sessoes)
    Relatorio().imprimir(estudos)
