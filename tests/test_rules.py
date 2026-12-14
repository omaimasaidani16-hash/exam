"""Règles métier."""


def test_liste_limitee_aux_projets_dont_on_est_membre(client, team):
    for role, expected in (("owner", 1), ("visitor", 1), ("outsider", 0)):
        response = client.get("/projects", headers=team["users"][role]["headers"])
        assert len(response.json()) == expected


def test_createur_devient_proprietaire(client, make_user):
    alice = make_user("alice")
    project = client.post("/projects", json={"name": "P"}, headers=alice["headers"]).json()
    assert project["members"] == [{"user_id": alice["id"], "role": "owner"}]


def test_regles_des_membres(client, team):
    owner = team["users"]["owner"]["headers"]
    url = f"/projects/{team['project_id']}/members"
    visitor = team["users"]["visitor"]["id"]
    outsider = team["users"]["outsider"]["id"]
    assert (
        client.post(url, json={"user_id": visitor, "role": "visitor"}, headers=owner).status_code
        == 409
    )
    assert (
        client.post(url, json={"user_id": 999, "role": "visitor"}, headers=owner).status_code == 404
    )
    assert (
        client.post(url, json={"user_id": outsider, "role": "owner"}, headers=owner).status_code
        == 422
    )
    assert client.delete(f"{url}/{outsider}", headers=owner).status_code == 404
    owner_id = team["users"]["owner"]["id"]
    assert client.delete(f"{url}/{owner_id}", headers=owner).status_code == 409


def test_assigne_doit_etre_membre(client, team):
    owner = team["users"]["owner"]["headers"]
    outsider = team["users"]["outsider"]["id"]
    url = f"/projects/{team['project_id']}/tasks"
    body = {"title": "T", "assignee_id": outsider}
    assert client.post(url, json=body, headers=owner).status_code == 422
    update = client.put(f"/tasks/{team['task_id']}", json={"assignee_id": outsider}, headers=owner)
    assert update.status_code == 422


def test_retrait_membre_desassigne_ses_taches(client, team):
    owner = team["users"]["owner"]["headers"]
    member = team["users"]["contributor"]["id"]
    task_url = f"/tasks/{team['task_id']}"
    client.put(task_url, json={"assignee_id": member}, headers=owner)
    client.delete(f"/projects/{team['project_id']}/members/{member}", headers=owner)
    assert client.get(task_url, headers=owner).json()["assignee_id"] is None


def test_put_ne_modifie_que_les_champs_envoyes(client, team):
    owner = team["users"]["owner"]["headers"]
    url = f"/tasks/{team['task_id']}"
    task = client.put(url, json={"status": "in_progress"}, headers=owner).json()
    assert (task["title"], task["status"]) == ("Tâche 1", "in_progress")
    assert client.put(url, json={"title": None}, headers=owner).status_code == 422
    assert client.put(url, json={"status": "inconnu"}, headers=owner).status_code == 422


def test_auteur_et_date_renseignes_par_le_serveur(client, team):
    member = team["users"]["contributor"]
    url = f"/tasks/{team['task_id']}/comments"
    created = client.post(url, json={"content": "ok"}, headers=member["headers"]).json()
    assert created["author_id"] == member["id"]
    assert created["created_at"].endswith("Z")
    forged = client.post(url, json={"content": "ok", "author_id": 1}, headers=member["headers"])
    assert forged.status_code == 422


def test_suppression_en_cascade(client, team):
    owner = team["users"]["owner"]["headers"]
    assert client.delete(f"/projects/{team['project_id']}", headers=owner).status_code == 204
    assert client.get(f"/tasks/{team['task_id']}", headers=owner).status_code == 404
    assert client.get("/projects", headers=owner).json() == []
