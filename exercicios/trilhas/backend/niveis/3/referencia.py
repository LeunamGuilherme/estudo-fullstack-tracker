"""Nível 3 — Cadastro e login com JWT

Implemente autenticação em memória:

    POST /cadastro  body {"usuario": "u", "senha": "s"} -> 201
                    usuário já existe ou faltam campos  -> 400
    POST /login     body {"usuario": "u", "senha": "s"} -> 200 {"token": "..."}
                    senha errada ou usuário inexistente -> 401
    GET  /perfil    header "Authorization: Bearer <token>" -> 200 {"usuario": "u"}
                    sem token ou token inválido          -> 401

Como o JWT entra:

    import jwt

    SECRET = "qualquer-segredo-seu"

    # no login:
    token = jwt.encode({"usuario": u}, SECRET, algorithm="HS256")

    # na rota protegida:
    auth = request.headers.get("Authorization", "")
    token = auth.removeprefix("Bearer ").strip()
    dados = jwt.decode(token, SECRET, algorithms=["HS256"])
    # jwt.decode lança exceção se o token for inválido/adulterado

Detalhe: guarde usuários num dict {usuario: senha}. Num app real
a senha ia com hash — aqui é exercício, texto puro vale.
"""
