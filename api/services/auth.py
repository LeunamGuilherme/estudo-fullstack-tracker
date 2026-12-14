"""api/services/auth.py — usuários, bcrypt e JWT. Sem FastAPI aqui."""

import os
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext

from api import deps

pwd_context = CryptContext(schemes=["bcrypt"])
SECRET = os.getenv("TRACKER_SECRET", "chave-dev-trocar-em-prod")
ALGORITHM = "HS256"


class AuthError(Exception):
    def __init__(self, status: int, detail: str):
        self.status = status
        self.detail = detail


def users_count() -> int:
    return deps.con.execute("SELECT COUNT(*) FROM users").fetchone()[0]


def register(name: str, password: str) -> dict:
    """Tracker é single-user: o registro só existe enquanto não há ninguém."""
    if users_count() > 0:
        raise AuthError(403, "registro fechado — já existe um usuário")
    name = name.strip()
    if not name or not password:
        raise AuthError(400, "nome e senha são obrigatórios")
    cur = deps.con.execute(
        "INSERT INTO users (name, password_hash) VALUES (?, ?)",
        (name, pwd_context.hash(password)),
    )
    deps.con.commit()
    return {"id": cur.lastrowid, "name": name}


def login(name: str, password: str) -> dict | None:
    row = deps.con.execute(
        "SELECT name, password_hash FROM users WHERE name = ?", (name,)
    ).fetchone()
    if row is None or not pwd_context.verify(password, row[1]):
        return None
    token = jwt.encode(
        {
            "sub": row[0],
            "exp": datetime.now(timezone.utc) + timedelta(hours=8),
        },
        SECRET,
        algorithm=ALGORITHM,
    )
    return {"access_token": token, "token_type": "bearer"}


def decode_token(token: str) -> str | None:
    try:
        return jwt.decode(token, SECRET, algorithms=[ALGORITHM]).get("sub")
    except JWTError:
        return None
