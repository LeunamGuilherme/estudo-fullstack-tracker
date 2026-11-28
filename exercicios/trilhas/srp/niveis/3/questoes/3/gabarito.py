# GABARITO — Biblioteca limpa (evoluir código limpo)
#
# Onde cada feature nova foi parar:
#
#   - Biblioteca (NOVA) -> a LÓGICA: total e média de páginas.
#     A média poderia ser calculada dentro do Relatorio — mas aí
#     ela teria regra de negócio E formatação juntas.
#   - BibliotecaArquivo ganhou salvar_resumo() -> resumo.txt é
#     arquivo, papel que já era dela.
#   - Relatorio mudou a assinatura: recebe (livros, bib) e só
#     imprime os valores prontos.

import json
from pathlib import Path


class Livro:
    def __init__(self, titulo, autor, paginas):
        self.titulo = titulo
        self.autor = autor
        self.paginas = paginas


class Biblioteca:
    # nova — os cálculos sobre o acervo: total e média.
    # nenhum print, nenhum arquivo
    def __init__(self, livros):
        self.livros = livros

    def total_paginas(self):
        return sum(l.paginas for l in self.livros)

    def media_paginas(self):
        return self.total_paginas() / len(self.livros)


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

    def salvar_resumo(self, texto):
        # feature nova — papel antigo: escrever arquivo
        Path("resumo.txt").write_text(texto, encoding="utf-8")


class Relatorio:
    # continua só apresentação — recebe os números prontos
    def imprimir(self, livros, bib):
        print("=== BIBLIOTECA ===")
        for l in livros:
            print(f"{l.titulo} ({l.autor}) — {l.paginas}p")
        print(f"média de páginas: {bib.media_paginas():.0f}")


if __name__ == "__main__":
    arq = BibliotecaArquivo("biblioteca.json")
    livros = [
        Livro("O Hobbit", "Tolkien", 300),
        Livro("1984", "Orwell", 200),
        Livro("O Senhor dos Anéis", "Tolkien", 400),
        Livro("Dom Casmurro", "Machado", 100),
    ]
    arq.salvar(livros)
    bib = Biblioteca(livros)
    Relatorio().imprimir(livros, bib)
    arq.salvar_resumo(f"total de páginas: {bib.total_paginas()}")
