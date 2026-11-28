# Questão — Biblioteca pessoal
#
# A god class do painel esquerdo faz 3 coisas: guarda livros,
# salva/carrega JSON e imprime o relatório. Divida em classes
# com uma responsabilidade cada.
#
# Sugestão:
#   - Biblioteca        -> guarda os livros (sem arquivo, sem print)
#   - BibliotecaArquivo -> salva e carrega o JSON
#   - Relatorio         -> recebe a lista e imprime formatado
#
# A demo abaixo precisa imprimir o relatório com "700" páginas.


import json


class Biblioteca:
    def __init__(self):
        self.livros = []
        self.arquivo = "biblioteca.json"

    def adicionar(self, titulo, autor, paginas):
        if paginas <= 0:
            print("páginas precisa ser positivo")
            return
        self.livros.append({
            "titulo": titulo, "autor": autor, "paginas": paginas,
        })

    def salvar(self):
        with open(self.arquivo, "w", encoding="utf-8") as f:
            json.dump(self.livros, f)

    def carregar(self):
        try:
            with open(self.arquivo, encoding="utf-8") as f:
                self.livros = json.load(f)
        except FileNotFoundError:
            pass

    def imprimir(self):
        print("=== BIBLIOTECA ===")
        for l in self.livros:
            print(f"{l['titulo']} ({l['autor']}) — {l['paginas']}p")
        total = sum(l["paginas"] for l in self.livros)
        print(f"total de páginas: {total}")


if __name__ == "__main__":
    bib = Biblioteca()
    bib.adicionar("O Hobbit", "Tolkien", 300)
    bib.adicionar("1984", "Orwell", 250)
    bib.adicionar("Dom Casmurro", "Machado", 150)
    bib.salvar()
    bib.imprimir()
