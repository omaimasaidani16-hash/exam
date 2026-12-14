"""Pagination, filtres, notifications et identifiants hors limites."""

import logging


def test_pagination(client, team):
    owner = team["users"]["owner"]["headers"]
    url = f"/projects/{team['project_id']}/tasks"
    for title in ("T2", "T3"):
        client.post(url, json={"title": title}, headers=owner)
    page = client.get(url, params={"limit": 2, "offset": 2}, headers=owner).json()
    assert [task["title"] for task in page] == ["T3"]
    for params in ({"limit": 0}, {"limit": 101}, {"offset": -1}):
        assert client.get("/projects", params=params, headers=owner).status_code == 422


def test_filtre_des_taches_par_statut(client, team):
    owner = team["users"]["owner"]["headers"]
    url = f"/projects/{team['project_id']}/tasks"
    client.post(url, json={"title": "Finie", "status": "done"}, headers=owner)
    done = client.get(url, params={"status": "done"}, headers=owner).json()
    assert [task["title"] for task in done] == ["Finie"]
    assert client.get(url, params={"status": "x"}, headers=owner).status_code == 422


def test_filtre_des_projets_par_utilisateur(client, team):
    users = team["users"]
    client.post("/projects", json={"name": "Seul"}, headers=users["owner"]["headers"])
    params = {"user_id": users["visitor"]["id"]}
    shared = client.get("/projects", params=params, headers=users["owner"]["headers"]).json()
    assert [project["name"] for project in shared] == ["Projet A"]
    # Le filtre ne révèle jamais les projets d'autrui.
    hidden = client.get("/projects", params=params, headers=users["outsider"]["headers"]).json()
    assert hidden == []


def test_notifications_simulees(client, team, caplog):
    owner = team["users"]["owner"]["headers"]
    member = team["users"]["contributor"]["id"]
    with caplog.at_level(logging.INFO, logger="notifications"):
        client.put(f"/tasks/{team['task_id']}", json={"assignee_id": member}, headers=owner)
        client.put(f"/tasks/{team['task_id']}", json={"assignee_id": member}, headers=owner)
    assert caplog.text.count("vous est assignée") == 1  # rien si l'assigné ne change pas


def test_identifiant_trop_grand(client, team):
    owner = team["users"]["owner"]["headers"]
    huge = 10**30
    for url in (f"/users/{huge}", f"/projects/{huge}", f"/tasks/{huge}"):
        assert client.get(url, headers=owner).status_code == 422
    body = {"title": "T", "assignee_id": huge}
    response = client.post(f"/projects/{team['project_id']}/tasks", json=body, headers=owner)
    assert response.status_code == 422
