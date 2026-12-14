from datetime import datetime, timedelta, timezone

import jwt

from app.core.config import settings


def test_signup_masque_le_mot_de_passe(client, password):
    response = client.post(
        "/signup", json={"email": "A@Test.com", "name": "A", "password": password}
    )
    assert response.status_code == 201
    assert response.json()["email"] == "a@test.com"
    assert not {"password", "password_hash"} & response.json().keys()


def test_email_en_double(client, make_user, password):
    make_user("alice")
    response = client.post(
        "/signup", json={"email": "ALICE@test.com", "name": "x", "password": password}
    )
    assert response.status_code == 409


def test_donnees_invalides(client):
    response = client.post("/signup", json={"email": "pas-un-email", "name": "", "password": "1"})
    assert response.status_code == 422


def test_login_refuse(client, make_user):
    make_user("alice")
    response = client.post(
        "/login", json={"email": "alice@test.com", "password": "mauvais"}
    )
    assert response.status_code == 401


def test_login_json_renvoie_un_jeton(client, password):
    client.post(
        "/signup",
        json={"email": "alice@test.com", "name": "alice", "password": password},
    )

    response = client.post(
        "/login", json={"email": "alice@test.com", "password": password}
    )

    assert response.status_code == 200
    assert response.json()["access_token"]
    assert response.json()["token_type"] == "bearer"


def test_get_user(client, make_user):
    alice = make_user("alice")
    assert client.get(f"/users/{alice['id']}", headers=alice["headers"]).status_code == 200
    assert client.get("/users/999", headers=alice["headers"]).status_code == 404


def test_jeton_obligatoire_et_valide(client, make_user):
    alice = make_user("alice")
    assert client.get("/projects").status_code == 401
    assert client.get(f"/users/{alice['id']}").status_code == 401
    assert client.get("/tasks/1").status_code == 401
    expired = jwt.encode(
        {"sub": str(alice["id"]), "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
        settings.secret_key,
        algorithm=settings.algorithm,
    )
    for token in ("abc", expired):
        headers = {"Authorization": f"Bearer {token}"}
        assert client.get("/projects", headers=headers).status_code == 401


def test_erreur_de_validation_ne_renvoie_pas_la_saisie(client):
    response = client.post(
        "/signup", json={"email": "a@test.com", "name": "a", "password": "court1"}
    )
    assert response.status_code == 422
    assert "court1" not in response.text
