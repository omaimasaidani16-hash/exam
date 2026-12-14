"""Base SQLite en mémoire, recréée pour chaque test."""

import secrets

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, build_engine, get_db
from app.main import app


@pytest.fixture(scope="session")
def password():
    return secrets.token_urlsafe(12)


@pytest.fixture
def client():
    engine = build_engine("sqlite://", poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def override_get_db():
        with factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)  # sans "with" : la base app.db n'est pas créée
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def make_user(client, password):
    def _make(name: str):
        credentials = {"email": f"{name}@test.com", "password": password}
        created = client.post("/signup", json={**credentials, "name": name})
        assert created.status_code == 201, created.text
        login = client.post(
            "/login", json=credentials
        )
        assert login.status_code == 200, login.text
        return {
            "id": created.json()["id"],
            "headers": {"Authorization": f"Bearer {login.json()['access_token']}"},
        }

    return _make


@pytest.fixture
def team(client, make_user):
    """Un projet avec les quatre profils, une tâche et un commentaire."""
    users = {name: make_user(name) for name in ("owner", "contributor", "visitor", "outsider")}
    owner = users["owner"]["headers"]
    project = client.post("/projects", json={"name": "Projet A"}, headers=owner).json()
    for role in ("contributor", "visitor"):
        response = client.post(
            f"/projects/{project['id']}/members",
            json={"user_id": users[role]["id"], "role": role},
            headers=owner,
        )
        assert response.status_code == 201, response.text
    task = client.post(
        f"/projects/{project['id']}/tasks", json={"title": "Tâche 1"}, headers=owner
    ).json()
    client.post(f"/tasks/{task['id']}/comments", json={"content": "Bonjour"}, headers=owner)
    return {"users": users, "project_id": project["id"], "task_id": task["id"]}
