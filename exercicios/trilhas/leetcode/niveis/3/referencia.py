"""Nível 3 — Parênteses válidos (sua primeira pilha)

Implemente is_valid(s) que recebe uma string contendo apenas os
caracteres ( ) [ ] { } e retorna True se todos os pares abrem e
fecham na ordem correta, senão False.

Exemplos:
    is_valid("()")      -> True
    is_valid("()[]{}")  -> True
    is_valid("(]")      -> False
    is_valid("([)]")    -> False   # ordem errada
    is_valid("{[]}")    -> True
    is_valid("((")      -> False

Dicas — como a pilha (stack) resolve:
  - para cada caractere de abertura, empilhe ele (list.append)
  - para cada fechamento, veja se o topo da pilha é o par dele
    (list[-1], list.pop())
  - no fim, a pilha precisa estar vazia
  - um dict {"(": ")", "[": "]", "{": "}"} ajuda a casar os pares
"""
