# evolve — tracker de evolução nos estudos

Aplicação **full-stack** que uso de verdade pra acompanhar meu roadmap de
estudos: front-end em HTML/JS vanilla + API **FastAPI** com arquitetura
em camadas, **SQLite**, autenticação **JWT** e suite de testes **pytest**.

O projeto começou em Python puro (stdlib) — CLI e um servidor
`http.server` — e foi migrado pra FastAPI mantendo **o mesmo contrato
`/api/*`**: o front-end nem percebeu a troca de backend.

## Destaques

- **Camadas reais**: `routers` (HTTP) → `services` (regra) → `db`/`storage` (persistência)
- **Migração JSON → SQLite**: o banco se semeia sozinho a partir dos JSONs no primeiro boot (`api/db.py`)
- **JWT**: login com bcrypt + token; todos os POSTs protegidos, GETs públicos
- **24 testes** com `TestClient`, rodando num banco temporário semeado pelos dados reais
- **Front-end vanilla**: dashboard, flashcards com modo revisão, whiteboard canvas com animações ("IA Show")

## Arquitetura

```
api/
  main.py        → app, exception handlers (erro de domínio → HTTP), serve o front
  deps.py        → init do banco + storage compartilhado
  db.py          → schema SQLite + seed a partir dos JSONs + queries
  schemas.py     → contratos Pydantic das requisições
  routers/       → roadmap, decks, boards, notes, auth (só HTTP)
  services/      → regra de negócio pura (levanta erros de domínio,
                   sem conhecer FastAPI)
tracker/
  models.py      → Topic, Roadmap, StudySession, JournalEntry (dataclasses)
  storage.py     → Storage (ABC) → JsonStorage | SqliteStorage
web/index.html   → SPA vanilla: dashboard, bizuário, entrevistas,
                   quadro (whiteboard), IA Show
tests/test_api.py → 24 testes de contrato HTTP
```

Decisões de design documentadas no código:

- **Erros de domínio** (`DeckError`, `BoardError`, `AuthError`) sobem do
  service e viram resposta HTTP num `@app.exception_handler` único
- **Colunas JSON** (`items`, `elements`, `frames`): blobs nunca
  consultados por partes — normalizar seria over-engineering
- **Registro único**: tracker pessoal, então `/auth/register` só aceita
  o primeiro usuário (depois retorna 403)

## Rodando

```bash
python -m venv api/.venv
api/.venv/Scripts/pip install -r api/requirements.txt
api/.venv/Scripts/uvicorn api.main:app --port 8005
```

Abra **http://localhost:8005** — no primeiro acesso o app pede pra criar
sua conta (único usuário permitido). Documentação interativa da API em
**/docs**.

Testes:

```bash
api/.venv/Scripts/python -m pytest tests -v
```

## API (resumo)

| Grupo | Rotas | Auth |
|---|---|---|
| `GET /api/roadmap`, `/api/activity`, `/api/topic/{id}` | dashboard e módulos | pública |
| `POST /api/topic/{id}/tick|complete|day|item/{n}/toggle|session|note` | progresso | JWT |
| `GET|POST /api/bizus`, `/api/entrevistas` (+ `/add`, `/delete`) | flashcards | GET pub / POST JWT |
| `GET|POST /api/boards` (+ `/save`, `/delete`) | whiteboard e animações | GET pub / POST JWT |
| `POST /api/session`, `/api/note` | sessões e diário | JWT |
| `POST /auth/register`, `/auth/login`, `GET /auth/me`, `/auth/status` | autenticação | pública |

## CLI (versão original em stdlib)

O projeto nasceu como CLI em Python puro — ainda funciona:

```bash
python main.py status      # resumo: progresso, horas, foco atual
python main.py tick 8      # conclui +1 lição do módulo 8
python main.py log 90 -t 8 -n "estudei SOLID"
python web/server.py       # dashboard original (stdlib http.server, :8001)
```

## Stack

Python 3.13 · FastAPI · SQLite · PyJWT (python-jose) · bcrypt (passlib) ·
pytest + TestClient · HTML/CSS/JS vanilla
