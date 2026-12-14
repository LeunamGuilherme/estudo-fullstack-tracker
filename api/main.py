"""api/main.py — backend FastAPI do tracker.

Migração do web/server.py (stdlib http.server) mantendo o MESMO
contrato /api/* — o index.html funciona sem nenhuma mudança.

Rode da raiz do repo:
    api/.venv/Scripts/uvicorn api.main:app --reload --port 8005
"""

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse

from api.deps import INDEX
from api.routers import auth, boards, decks, notes, roadmap
from api.services.auth import AuthError
from api.services.boards import BoardError
from api.services.decks import DeckError

app = FastAPI(title="estudo-tracker-api")


@app.exception_handler(DeckError)
@app.exception_handler(BoardError)
@app.exception_handler(AuthError)
def domain_error(request: Request, exc):
    """Erro de negócio do service vira resposta HTTP com status certo."""
    return JSONResponse({"detail": exc.detail}, status_code=exc.status)


# decks é catch-all (/{deck}) — precisa ser o último pra não
# engolir /api/session e /api/note
app.include_router(auth.router)
app.include_router(roadmap.router)
app.include_router(boards.router)
app.include_router(notes.router)
app.include_router(decks.router)


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(INDEX)
