from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.controllers.task import TaskController
from app.dependencies.permissions import task_editor, task_reader, tasks_editor, tasks_reader
from app.dependencies.providers import get_task_controller
from app.models import Project, Task, TaskStatus
from app.routes.docs import errors
from app.schemas.common import Pagination
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate

router = APIRouter(tags=["Tâches"])
Controller = Annotated[TaskController, Depends(get_task_controller)]


@router.get(
    "/projects/{project_id}/tasks",
    response_model=list[TaskRead],
    summary="Lister les tâches d'un projet",
    responses=errors(401, 404),
)
def list_tasks(
    project: Annotated[Project, Depends(tasks_reader)],
    controller: Controller,
    page: Annotated[Pagination, Depends()],
    task_status: Annotated[
        TaskStatus | None, Query(alias="status", description="Filtrer par statut")
    ] = None,
):
    return controller.list(project, page, task_status)


@router.post(
    "/projects/{project_id}/tasks",
    response_model=TaskRead,
    status_code=status.HTTP_201_CREATED,
    summary="Créer une tâche (propriétaire, contributeur)",
    responses=errors(401, 403, 404),
)
def create_task(
    data: TaskCreate, project: Annotated[Project, Depends(tasks_editor)], controller: Controller
):
    return controller.create(project, data)


@router.get(
    "/tasks/{id}",
    response_model=TaskRead,
    summary="Consulter une tâche",
    responses=errors(401, 404),
)
def get_task(task: Annotated[Task, Depends(task_reader)]):
    return task


@router.put(
    "/tasks/{id}",
    response_model=TaskRead,
    summary="Modifier une tâche (propriétaire, contributeur)",
    responses=errors(401, 403, 404),
)
def update_task(
    data: TaskUpdate, task: Annotated[Task, Depends(task_editor)], controller: Controller
):
    return controller.update(task, data)


@router.delete(
    "/tasks/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer une tâche (propriétaire, contributeur)",
    responses=errors(401, 403, 404),
)
def delete_task(task: Annotated[Task, Depends(task_editor)], controller: Controller):
    controller.delete(task)
