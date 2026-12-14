"""Matrice des droits : chaque endpoint protégé, pour chaque rôle."""

import pytest

ROLES = ("owner", "contributor", "visitor", "outsider")

# méthode, url, corps, codes attendus dans l'ordre de ROLES
MATRIX = [
    ("GET", "/projects/{p}", None, (200, 200, 200, 404)),
    ("PUT", "/projects/{p}", {"name": "Nouveau"}, (200, 200, 403, 404)),
    ("DELETE", "/projects/{p}", None, (204, 403, 403, 404)),
    (
        "POST",
        "/projects/{p}/members",
        {"user_id": "{new}", "role": "visitor"},
        (201, 403, 403, 404),
    ),
    ("DELETE", "/projects/{p}/members/{visitor}", None, (204, 403, 403, 404)),
    ("GET", "/projects/{p}/tasks", None, (200, 200, 200, 404)),
    ("POST", "/projects/{p}/tasks", {"title": "T"}, (201, 201, 403, 404)),
    ("GET", "/tasks/{t}", None, (200, 200, 200, 404)),
    ("PUT", "/tasks/{t}", {"status": "done"}, (200, 200, 403, 404)),
    ("DELETE", "/tasks/{t}", None, (204, 204, 403, 404)),
    ("GET", "/tasks/{t}/comments", None, (200, 200, 200, 404)),
    ("POST", "/tasks/{t}/comments", {"content": "c"}, (201, 201, 403, 404)),
]


@pytest.mark.parametrize("role", ROLES)
@pytest.mark.parametrize(
    "method,url,body,expected", MATRIX, ids=[f"{m} {u}" for m, u, *_ in MATRIX]
)
def test_matrice(client, team, make_user, method, url, body, expected, role):
    newcomer = make_user("newcomer")
    url = url.format(
        p=team["project_id"], t=team["task_id"], visitor=team["users"]["visitor"]["id"]
    )
    if body and body.get("user_id") == "{new}":
        body = {**body, "user_id": newcomer["id"]}
    response = client.request(method, url, json=body, headers=team["users"][role]["headers"])
    assert response.status_code == expected[ROLES.index(role)], response.text
