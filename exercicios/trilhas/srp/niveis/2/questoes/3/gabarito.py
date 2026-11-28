# GABARITO — Biblioteca pessoal
#
# A god class misturava dados + arquivo + tela. Divisão:
#   - Biblioteca        -> DADOS: lista de livros, validação e
#                          o cálculo do total de páginas.
#   - BibliotecaArquivo -> PERSISTÊNCIA: salvar/carregar JSON.
#   - Relatorio         -> APRESENTAÇÃO: lista + total formatados.
#
# Repare: total_paginas() ficou na Biblioteca (é regra de
# negócio sobre os dados) e não no Relatorio — a tela só exibe.

import json


class Biblioteca:
    def __init__(self):
        self.livros = []

    def adicionar(self, titulo, autor, paginas):
        if paginas <= 0:
            return False  # valida sem imprimir
        self.livros.append({
            "titulo": titulo, "autor": autor, "paginas": paginas,
        })
        return True

    def total_paginas(self):
        return sum(l["paginas"] for l in self.livros)


class BibliotecaArquivo:
    # única classe que toca em arquivo
    def __init__(self, arquivo):
        self.arquivo = arquivo

    def salvar(self, livros):
        with open(self.arquivo, "w", encoding="utf-8") as f:
            json.dump(livros, f)

    def carregar(self):
        try:
            with open(self.arquivo, encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            return []


class Relatorio:
    # única classe que toca em print
    def imprimir(self, biblioteca):
        print("=== BIBLIOTECA ===")
        for l in biblioteca.livros:
            print(f"{l['titulo']} ({l['autor']}) — {l['paginas']}p")
        print(f"total de páginas: {biblioteca.total_paginas()}")


if __name__ == "__main__":
    bib = Biblioteca()
    bib.adicionar("O Hobbit", "Tolkien", 300)
    bib.adicionar("1984", "Orwell", 250)
    bib.adicionar("Dom Casmurro", "Machado", 150)
    BibliotecaArquivo("biblioteca.json").salvar(bib.livros)
    Relatorio().imprimir(bib)
