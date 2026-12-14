"""tests/test_api.py — suite do backend FastAPI do tracker.

Cada teste roda numa CÓPIA dos dados (tmp_path) — nada aqui toca
nos arquivos reais de data/. Rode da raiz do repo:

    api/.venv/Scripts/python.exe -m pytest tests -v
"""

import shutil
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api import deps
from api.main import app

client = TestClient(app)
DATA = Path(__file__).resolve().parent.parent / "data"


@pytest.fixture(autouse=True)
def dados_isolados(tmp_path):
    """Banco temporário semeado por uma cópia dos JSONs reais.

    Cada teste roda a migração JSON -> SQLite do zero — nada toca
    nos arquivos nem no tracker.db de verdade.
    """
    tmp_data = tmp_path / "data"
    shutil.copytree(DATA, tmp_data,
                    ignore=shutil.ignore_patterns("tracker.db"))
    deps.init(tmp_path / "tracker.db", tmp_data)

    # todo teste já nasce autenticado — os POSTs exigem token
    client.post("/auth/register", json={"name": "tester", "password": "123"})
    token = client.post(
        "/auth/login", json={"name": "tester", "password": "123"}
    ).json()["access_token"]
    client.headers["Authorization"] = f"Bearer {token}"
    yield
    client.headers.pop("Authorization", None)
    deps.init()  # religa no banco real


# ---------- auth ----------

def test_auth_status_e_registro_fechado():
    # a fixture já registrou "tester" — segundo registro é bloqueado
    assert client.get("/auth/status").json() == {"users": 1}
    r = client.post("/auth/register",
                    json={"name": "outro", "password": "x"})
    assert r.status_code == 403


def test_auth_login_errado_generico():
    r1 = client.post("/auth/login",
                     json={"name": "tester", "password": "errada"})
    r2 = client.post("/auth/login",
                     json={"name": "ninguem", "password": "x"})
    assert r1.status_code == r2.status_code == 401
    assert r1.json() == r2.json()


def test_auth_me():
    token = client.headers["Authorization"].split()[1]
    r = client.get("/auth/me")
    assert r.status_code == 200
    assert r.json() == {"name": "tester"}


def test_post_sem_token_401():
    salvo = client.headers.pop("Authorization")
    try:
        assert client.post("/api/session",
                           json={"minutes": 10}).status_code == 401
        assert client.post("/api/boards",
                           json={"nome": "x"}).status_code == 401
        assert client.post("/api/topic/1/tick").status_code == 401
        # token adulterado também barra
        client.headers["Authorization"] = "Bearer token.falso.123"
        assert client.post("/api/session",
                           json={"minutes": 10}).status_code == 401
        # GETs continuam públicos (dashboard carrega sem login)
        assert client.get("/api/roadmap").status_code == 200
    finally:
        client.headers["Authorization"] = salvo


# ---------- básicos ----------

def test_index():
    r = client.get("/")
    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]


def test_roadmap():
    r = client.get("/api/roadmap")
    assert r.status_code == 200
    data = r.json()
    assert "stats" in data and "phases" in data
    assert data["stats"]["modules_total"] > 0
    assert len(data["phases"]) > 0


def test_activity():
    r = client.get("/api/activity")
    assert r.status_code == 200
    assert {"sessions", "journal", "topics"} <= set(r.json())


def test_topic_detail_e_404():
    r = client.get("/api/topic/1")
    assert r.status_code == 200
    assert "title" in r.json() and "items" in r.json()

    r = client.get("/api/topic/99999")
    assert r.status_code == 404


# ---------- mutações de módulo ----------

def test_topic_day_toggle():
    r = client.post("/api/topic/1/day", json={"day": "2099-01-01"})
    assert r.status_code == 200
    assert "2099-01-01" in r.json()["study_dates"]

    r = client.post("/api/topic/1/day", json={"day": "2099-01-01"})
    assert "2099-01-01" not in r.json()["study_dates"]


def test_topic_tick_marca_proximo_item():
    antes = client.get("/api/topic/1").json()["lessons_done"]
    r = client.post("/api/topic/1/tick")
    assert r.status_code == 200
    assert r.json()["lessons_done"] == antes + 1


def test_topic_complete_e_item_toggle():
    r = client.post("/api/topic/2/complete")
    assert r.status_code == 200
    t = r.json()
    assert t["lessons_done"] == t["lessons_total"]

    # desmarca o primeiro item de volta
    r = client.post("/api/topic/2/item/0/toggle")
    assert r.json()["items"][0]["done"] is False


def test_topic_inexistente_404():
    assert client.post("/api/topic/99999/tick").status_code == 404


# ---------- sessões e notas ----------

def test_session_validacao():
    # minutes <= 0 agora falha no schema (Field(gt=0)) -> 422
    assert client.post("/api/session",
                       json={"minutes": 0}).status_code == 422
    assert client.post("/api/session",
                       json={"minutes": -5}).status_code == 422


def test_validacao_declarativa_path_e_query():
    # Path(ge=1): id 0/negativo nem chega na rota
    assert client.get("/api/topic/0").status_code == 422
    assert client.post("/api/topic/-1/tick").status_code == 422
    # Query: limit fora do intervalo -> 422; dentro -> funciona
    assert client.get("/api/activity?limit=0").status_code == 422
    r = client.get("/api/activity?limit=2")
    assert r.status_code == 200
    assert len(r.json()["sessions"]) <= 2
    # DayIn: formato de data inválido -> 422
    assert client.post("/api/topic/1/day",
                       json={"day": "13/13/2013"}).status_code == 422


def test_session_cria_e_aparece_na_activity():
    r = client.post(
        "/api/session", json={"minutes": 25, "note": "teste", "topic_id": 1}
    )
    assert r.status_code == 200
    sessao = r.json()
    assert sessao["minutes"] == 25
    assert sessao["topic"] is not None

    activity = client.get("/api/activity").json()
    assert activity["sessions"][0]["note"] == "teste"


def test_note():
    assert client.post("/api/note", json={"text": "  "}).status_code == 400
    r = client.post("/api/note", json={"text": "anotação de teste"})
    assert r.status_code == 200
    assert r.json()["text"] == "anotação de teste"


def test_topic_session_e_note():
    r = client.post("/api/topic/1/session", json={"minutes": 10})
    assert r.status_code == 200
    assert r.json()["topic"] == client.get("/api/topic/1").json()["title"]

    r = client.post("/api/topic/1/note", json={"text": "nota do módulo"})
    assert r.status_code == 200


# ---------- decks (bizus + entrevistas) ----------

@pytest.mark.parametrize("deck", ["bizus", "entrevistas"])
def test_decks_list_e_get(deck):
    r = client.get(f"/api/{deck}")
    assert r.status_code == 200
    topicos = r.json()
    assert len(topicos) > 0
    assert {"id", "nome", "total"} <= set(topicos[0])

    r = client.get(f"/api/{deck}/{topicos[0]['id']}")
    assert r.status_code == 200
    assert "bizus" in r.json()


def test_deck_inexistente():
    assert client.get("/api/nao-existe").status_code == 404
    assert client.get("/api/bizus/id-que-nao-tem").status_code == 404


def test_deck_criar_e_duplicado():
    r = client.post("/api/bizus", json={"nome": "Deck de Teste"})
    assert r.status_code == 200
    assert r.json()["id"] == "deck-de-teste"

    r = client.post("/api/bizus", json={"nome": "Deck de Teste"})
    assert r.status_code == 400

    assert client.post("/api/bizus", json={"nome": "  "}).status_code == 400


def test_card_add_delete_roundtrip():
    r = client.post(
        "/api/bizus/python-basico/add",
        json={"titulo": "card de teste", "conteudo": "conteúdo"},
    )
    assert r.status_code == 200
    bizu = r.json()
    assert bizu["titulo"] == "card de teste"

    r = client.post(f"/api/bizus/python-basico/delete/{bizu['id']}")
    assert r.status_code == 200

    r = client.post(f"/api/bizus/python-basico/delete/{bizu['id']}")
    assert r.status_code == 404


def test_card_validacao():
    assert (
        client.post(
            "/api/bizus/python-basico/add",
            json={"titulo": "", "conteudo": "x"},
        ).status_code
        == 400
    )
    # board que não existe -> 404
    assert (
        client.post(
            "/api/bizus/python-basico/add",
            json={"titulo": "t", "board": "quadro-falso"},
        ).status_code
        == 404
    )


# ---------- boards ----------

def test_boards_crud_completo():
    # create
    r = client.post("/api/boards", json={"nome": "Board de Teste"})
    assert r.status_code == 200
    bid = r.json()["id"]

    # save com elements + frames
    r = client.post(
        f"/api/boards/{bid}/save",
        json={
            "elements": [{"type": "rect", "x": 0}],
            "frames": [[{"type": "rect"}]],
        },
    )
    assert r.status_code == 200
    assert r.json()["total"] == 1

    # get devolve o que salvou
    b = client.get(f"/api/boards/{bid}").json()
    assert b["elements"] == [{"type": "rect", "x": 0}]
    assert b["frames"] == [[{"type": "rect"}]]

    # aparece na listagem com contadores
    boards = client.get("/api/boards").json()
    encontrado = next(x for x in boards if x["id"] == bid)
    assert encontrado["total"] == 1 and encontrado["frames"] == 1

    # delete
    assert client.post(f"/api/boards/{bid}/delete").status_code == 200
    assert client.get(f"/api/boards/{bid}").status_code == 404


def test_board_erros():
    assert client.post("/api/boards", json={"nome": " "}).status_code == 400
    assert (
        client.post(
            "/api/boards/falso/save", json={"elements": []}
        ).status_code
        == 404
    )
    assert (
        client.post("/api/boards/falso/delete").status_code == 404
    )


# ---------- regras de negócio (service direto, sem HTTP) ----------
# O contrato HTTP a gente já cobre; aqui testamos a REGRA isolada —
# se amanhã o service for chamado por um CLI/bot, esses testes valem.

from api.services import auth as auth_svc
from api.services import decks as decks_svc


def test_service_add_card_sem_titulo_nem_conteudo():
    with pytest.raises(decks_svc.DeckError) as e:
        decks_svc.add_card("bizus", "python-basico", "  ", "  ", "")
    assert e.value.status == 400


def test_service_add_card_board_inexistente():
    with pytest.raises(decks_svc.DeckError) as e:
        decks_svc.add_card(
            "bizus", "python-basico", "t", "", "quadro-falso"
        )
    assert e.value.status == 404


def test_service_register_fecha_depois_do_primeiro():
    # a fixture já registrou "tester" — o service barra o segundo
    with pytest.raises(auth_svc.AuthError) as e:
        auth_svc.register("outro", "x")
    assert e.value.status == 403


def test_service_decode_token_lixo():
    assert auth_svc.decode_token("nao-e-jwt") is None


def test_service_login_senha_errada_none():
    assert auth_svc.login("tester", "errada") is None
    assert auth_svc.login("ninguem", "x") is None
