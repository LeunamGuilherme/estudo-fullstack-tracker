"""Nível 2 — Two Sum (o problema #1 do LeetCode)

Implemente two_sum(nums, target) que retorna os ÍNDICES de dois
números da lista que somam `target`.

  - retorne uma tupla (i, j) com i != j
  - sempre existe exatamente uma solução
  - não pode usar o mesmo elemento duas vezes

Exemplos:
    two_sum([2, 7, 11, 15], 9)  -> (0, 1)   # nums[0] + nums[1] == 9
    two_sum([3, 2, 4], 6)       -> (1, 2)
    two_sum([3, 3], 6)          -> (0, 1)

Dicas:
  - Força bruta (dois loops) funciona — mas pense no dicionário:
    para cada número x, o "complemento" é target - x. Se você já
    viu o complemento antes, achou o par.
  - Guardar o índice como valor do dict resolve em UMA passada.
"""
