import jwt
from flask import Flask, jsonify, request

app = Flask(__name__)
SECRET = "troque-por-um-segredo-seu"

usuarios = {}

# implemente as 3 rotas do enunciado:
#   POST /cadastro
#   POST /login
#   GET  /perfil   (protegida por Authorization: Bearer <token>)
