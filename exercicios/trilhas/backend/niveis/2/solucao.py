from flask import Flask, jsonify, request

app = Flask(__name__)

tarefas = []
proximo_id = 1

# implemente as 4 rotas do enunciado:
#   GET    /tarefas
#   POST   /tarefas
#   PUT    /tarefas/<int:tid>
#   DELETE /tarefas/<int:tid>
