from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, status

from app.controllers.project import ProjectController
from app.dependencies.auth import CurrentUser
from app.dependencies.permissions import project_editor, project_owner, project_reader
from app.dependencies.providers import get_project_controller
from app.models import Project
from app.routes.docs import errors
from app.schemas.common import Pagination
from app.schemas.project import (
    MemberCreate,
    MemberRead,
    ProjectCreate,
    ProjectDetail,
    ProjectRead,
    ProjectUpdate,
)

router = APIRouter(prefix="/projects", tags=["Projets et membres"])
Controller = Annotated[ProjectController, Depends(get_project_controller)]


@router.get(
    "",
    response_model=list[ProjectRead],
    summary="Lister mes projets",
    responses=errors(401),
)
def list_projects(
    user: CurrentUser,
    controller: Controller,
    page: Annotated[Pagination, Depends()],
    user_id: Annotated[
        int | None,
        Query(
            ge=1, le=2**63 - 1, description="Seulement les projets partagés avec cet utilisateur"
        ),
    ] = None,
):
    return controller.list(user, page, user_id)


@router.post(
    "",
    response_model=ProjectDetail,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un projet (je deviens propriétaire)",
    responses=errors(401),
)
def create_project(data: ProjectCreate, user: CurrentUser, controller: Controller):
    return controller.create(data, user)


@router.get(
    "/{id}",
    response_model=ProjectDetail,
    summary="Consulter un projet et ses membres",
    responses=errors(401, 404),
)
def get_project(project: Annotated[Project, Depends(project_reader)]):
    return project


@router.put(
    "/{id}",
    response_model=ProjectDetail,
    summary="Modifier un projet (propriétaire, contributeur)",
    responses=errors(401, 403, 404),
)
def update_project(
    data: ProjectUpdate,
    project: Annotated[Project, Depends(project_editor)],
    controller: Controller,
):
    return controller.update(project, data)


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer un projet (propriétaire)",
    responses=errors(401, 403, 404),
)
def delete_project(project: Annotated[Project, Depends(project_owner)], controller: Controller):
    controller.delete(project)


@router.post(
    "/{id}/members",
    response_model=MemberRead,
    status_code=status.HTTP_201_CREATED,
    summary="Ajouter un membre (propriétaire)",
    responses=errors(401, 403, 404, 409),
)
def add_member(
    data: MemberCreate, project: Annotated[Project, Depends(project_owner)], controller: Controller
):
    return controller.add_member(project, data)


@router.delete(
    "/{id}/members/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Retirer un membre (propriétaire)",
    responses=errors(401, 403, 404, 409),
)
def remove_member(
    user_id: Annotated[int, Path(ge=1, le=2**63 - 1)],
    project: Annotated[Project, Depends(project_owner)],
    controller: Controller,
):
    controller.remove_member(project, user_id)
