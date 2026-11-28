"""Nível 1 — Primeira API com Flask

Crie um app Flask com duas rotas GET:

    GET /ping    -> {"status": "ok"}    (HTTP 200)
    GET /tarefas -> {"tarefas": [...]}  (HTTP 200, lista JSON)

O mínimo de uma API Flask:

    from flask import Flask, jsonify

    app = Flask(__name__)

    @app.get("/ping")
    def ping():
        return jsonify({"status": "ok"})

O verificador importa o objeto `app` da sua solução e faz
requisições de teste nele — o papel que o Insomnia/Postman faria,
mas automático.
"""
