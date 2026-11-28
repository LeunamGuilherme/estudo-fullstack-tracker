import json
from pathlib import Path


class SistemaDeEstudos:
    """A "god class": guarda dados, salva em disco, valida e imprime."""

    def __init__(self, arquivo: str):
        self.arquivo = arquivo
        self.sessoes: list[dict] = []
        if Path(self.arquivo).exists():
            with open(self.arquivo, encoding="utf-8") as f:
                self.sessoes = json.load(f)["sessoes"]

    def adicionar_sessao(self, tema: str, minutos: int) -> None:
        if minutos <= 0:
            print("Erro: minutos deve ser positivo!")
            return
        self.sessoes.append({"tema": tema, "minutos": minutos})
        with open(self.arquivo, "w", encoding="utf-8") as f:
            json.dump({"sessoes": self.sessoes}, f, ensure_ascii=False, indent=2)
        print(f"Sessão salva: {tema} ({minutos} min)")

    def relatorio(self) -> None:
        total = sum(s["minutos"] for s in self.sessoes)
        print("\n===== RELATÓRIO =====")
        print(f"Sessões: {len(self.sessoes)}")
        print(f"Total: {total} min ({total // 60}h{total % 60:02d})")
        for s in self.sessoes:
            print(f"  - {s['tema']}: {s['minutos']} min")


if __name__ == "__main__":
    sistema = SistemaDeEstudos("demo.json")
    sistema.adicionar_sessao("POO", 45)
    sistema.adicionar_sessao("SOLID", 30)
    sistema.adicionar_sessao("Testes", 45)
    sistema.relatorio()
