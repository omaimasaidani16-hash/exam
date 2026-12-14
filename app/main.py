from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models  # noqa: F401  (enregistre les tables)
from app.core.database import Base, engine
from app.core.exceptions import register_exception_handlers
from app.routes import auth, comments, projects, tasks, users


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(engine)
    yield


DESCRIPTION = """
Projets, tâches et commentaires avec droits d'accès par rôle.

**Pour essayer** : `POST /signup`, puis `POST /login` avec email et mot de passe en JSON.
Collez ensuite le jeton JWT obtenu dans **Authorize**.

| Rôle | Droits |
|---|---|
| owner | tout, y compris supprimer le projet et gérer les membres |
| contributor | modifier le projet, gérer les tâches, commenter |
| visitor | consulter |
| non membre | rien (404) |
"""

app = FastAPI(
    title="API de projets collaboratifs",
    description=DESCRIPTION,
    version="1.0.0",
    lifespan=lifespan,
)
register_exception_handlers(app)
for module in (auth, users, projects, tasks, comments):
    app.include_router(module.router)
