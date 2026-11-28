# Nível 3 — evoluir código limpo SEM misturar responsabilidades
#
# O código abaixo já está refatorado. Adicione sem bagunçar:
#   1. no relatório: média de páginas dos livros (esperado: 250)
#   2. salvar "resumo.txt" contendo o total de páginas (1000)
#
# Pense: média é responsabilidade de quem? E escrever o arquivo,
# de quem? Talvez precise de classe(s) nova(s).
#
# O verificador exige:
#   1. código roda e imprime a biblioteca
#   2. saída contém a média "250" (com "media"/"média" no texto)
#   3. resumo.txt é criado com "1000" dentro
#   4. nenhuma classe mistura arquivo/JSON com print

import json
from pathlib import Path


class Livro:
    def __init__(self, titulo, autor, paginas):
        self.titulo = titulo
        self.autor = autor
        self.paginas = paginas


class BibliotecaArquivo:
    def __init__(self, arquivo):
        self.arquivo = arquivo

    def carregar(self):
        if not Path(self.arquivo).exists():
            return []
        raw = json.loads(Path(self.arquivo).read_text(encoding="utf-8"))
        return [
            Livro(l["titulo"], l["autor"], l["paginas"])
            for l in raw["livros"]
        ]

    def salvar(self, livros):
        raw = {"livros": [
            {"titulo": l.titulo, "autor": l.autor, "paginas": l.paginas}
            for l in livros
        ]}
        Path(self.arquivo).write_text(
            json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")


class Relatorio:
    def imprimir(self, livros):
        print("=== BIBLIOTECA ===")
        for l in livros:
            print(f"{l.titulo} ({l.autor}) — {l.paginas}p")


if __name__ == "__main__":
    arq = BibliotecaArquivo("biblioteca.json")
    livros = [
        Livro("O Hobbit", "Tolkien", 300),
        Livro("1984", "Orwell", 200),
        Livro("O Senhor dos Anéis", "Tolkien", 400),
        Livro("Dom Casmurro", "Machado", 100),
    ]
    arq.salvar(livros)
    Relatorio().imprimir(livros)
