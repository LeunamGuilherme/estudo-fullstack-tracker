"""api/routers/auth.py — /auth/* e a dependency que protege os POSTs."""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from api.services import auth as service

router = APIRouter(prefix="/auth", tags=["auth"])
bearer = HTTPBearer(auto_error=False)


class UserIn(BaseModel):
    name: str
    password: str


class MeOut(BaseModel):
    name: str


def get_current_user(
    cred: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> str:
    if cred is None:
        raise HTTPException(status_code=401, detail="Token ausente")
    name = service.decode_token(cred.credentials)
    if name is None:
        raise HTTPException(status_code=401, detail="Token inválido ou expirado")
    return name


@router.get("/status")
def status():
    """O front usa pra saber se mostra 'Entrar' ou 'Criar conta'."""
    return {"users": service.users_count()}


@router.post("/register", status_code=201)
def register(user: UserIn):
    return service.register(user.name, user.password)


@router.post("/login")
def login(user: UserIn):
    result = service.login(user.name, user.password)
    if result is None:
        raise HTTPException(status_code=401, detail="Nome ou senha incorretos")
    return result


@router.get("/me", response_model=MeOut)
def me(user: str = Depends(get_current_user)):
    return {"name": user}
