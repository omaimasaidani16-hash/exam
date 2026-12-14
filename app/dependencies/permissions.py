"""Contrôle des droits d'accès par rôle sur le projet.

Un non-membre reçoit un 404 (l'existence du projet n'est pas révélée) ;
un membre dont le rôle est insuffisant reçoit un 403.

require_project et require_task fabriquent une dépendance FastAPI à partir des
rôles autorisés. "param" est le nom de l'identifiant dans l'URL.
"""

from collections.abc import Callable
from typing import Annotated

from fastapi import Path

from app.core.exceptions import ForbiddenError, NotFoundError
from app.dependencies.auth import CurrentUser
from app.dependencies.providers import DbSession
from app.interfaces.repositories import IProjectRepository
from app.models import Project, Role, Task, User
from app.repositories.project import ProjectRepository
from app.repositories.task import TaskRepository

READ = (Role.OWNER, Role.CONTRIBUTOR, Role.VISITOR)
WRITE = (Role.OWNER, Role.CONTRIBUTOR)
OWNER = (Role.OWNER,)


def authorize(
    projects: IProjectRepository,
    project_id: int,
    user: User,
    allowed: tuple[Role, ...],
    not_found: str = "Projet introuvable",
) -> None:
    member = projects.get_member(project_id, user.id)
    if member is None:
        raise NotFoundError(not_found)
    if member.role not in allowed:
        raise ForbiddenError("Votre rôle sur ce projet ne permet pas cette action")


def require_project(allowed: tuple[Role, ...], param: str) -> Callable[..., Project]:
    def dependency(
        project_id: Annotated[int, Path(alias=param, ge=1, le=2**63 - 1)],
        user: CurrentUser,
        db: DbSession,
    ) -> Project:
        projects = ProjectRepository(db)
        authorize(projects, project_id, user, allowed)
        return projects.get(project_id)

    return dependency


def require_task(allowed: tuple[Role, ...], param: str) -> Callable[..., Task]:
    def dependency(
        task_id: Annotated[int, Path(alias=param, ge=1, le=2**63 - 1)],
        user: CurrentUser,
        db: DbSession,
    ) -> Task:
        task = TaskRepository(db).get(task_id)
        if task is None:
            raise NotFoundError("Tâche introuvable")
        authorize(ProjectRepository(db), task.project_id, user, allowed, "Tâche introuvable")
        return task

    return dependency


# /projects/{id}
project_reader = require_project(READ, "id")
project_editor = require_project(WRITE, "id")
project_owner = require_project(OWNER, "id")
# /projects/{project_id}/tasks
tasks_reader = require_project(READ, "project_id")
tasks_editor = require_project(WRITE, "project_id")
# /tasks/{id}
task_reader = require_task(READ, "id")
task_editor = require_task(WRITE, "id")
# /tasks/{task_id}/comments
comments_reader = require_task(READ, "task_id")
comments_writer = require_task(WRITE, "task_id")
