"""Nível 1 — FizzBuzz

O clássico de aquecimento de lógica.

Implemente a função fizzbuzz(n) que retorna uma lista com os
números de 1 até n, mas:

  - múltiplos de 3  -> "Fizz"
  - múltiplos de 5  -> "Buzz"
  - múltiplos de 15 -> "FizzBuzz"

Exemplos:
    fizzbuzz(5)  -> [1, 2, "Fizz", 4, "Buzz"]
    fizzbuzz(15) -> [..., 13, 14, "FizzBuzz"]

Dicas:
  - % (módulo) diz se um número é múltiplo de outro: n % 3 == 0
  - A ORDEM dos ifs importa: teste o caso de 15 antes dos outros
    (ou use uma condição que cubra os dois)
"""
