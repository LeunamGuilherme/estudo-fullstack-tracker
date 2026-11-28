"""Nível 2 — CRUD completo com validação

Implemente um CRUD de tarefas em memória (lista Python mesmo):

    GET    /tarefas        -> {"tarefas": [{"id": 1, "titulo": "..."}, ...]}
    POST   /tarefas        body {"titulo": "x"} -> 201, retorna a tarefa criada
                           body sem "titulo"   -> 400 {"erro": "mensagem clara"}
    PUT    /tarefas/<id>   body {"titulo": "x"} -> 200, atualiza
                           id inexistente      -> 404
    DELETE /tarefas/<id>                        -> 200 ou 204
                           id inexistente      -> 404

Peças do Flask que você vai usar:

    @app.post("/tarefas")              # método POST
    @app.put("/tarefas/<int:tid>")     # <id> vira argumento int
    @app.delete("/tarefas/<int:tid>")
    request.get_json(silent=True)      # lê o body JSON (None se inválido)
    return jsonify({...}), 201         # resposta + status code

Regras do jogo:
  - os ids começam em 1 e incrementam (contador simples ou max+1)
  - erros precisam devolver JSON com campo "erro" e mensagem clara
"""
