from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.controllers.comment import CommentController
from app.dependencies.auth import CurrentUser
from app.dependencies.permissions import comments_reader, comments_writer
from app.dependencies.providers import get_comment_controller
from app.models import Task
from app.routes.docs import errors
from app.schemas.comment import CommentCreate, CommentRead
from app.schemas.common import Pagination

router = APIRouter(prefix="/tasks/{task_id}/comments", tags=["Commentaires"])
Controller = Annotated[CommentController, Depends(get_comment_controller)]


@router.get(
    "",
    response_model=list[CommentRead],
    summary="Lister les commentaires d'une tâche",
    responses=errors(401, 404),
)
def list_comments(
    task: Annotated[Task, Depends(comments_reader)],
    controller: Controller,
    page: Annotated[Pagination, Depends()],
):
    return controller.list(task, page)


@router.post(
    "",
    response_model=CommentRead,
    status_code=status.HTTP_201_CREATED,
    summary="Commenter une tâche (propriétaire, contributeur)",
    responses=errors(401, 403, 404),
)
def create_comment(
    data: CommentCreate,
    task: Annotated[Task, Depends(comments_writer)],
    user: CurrentUser,
    controller: Controller,
):
    return controller.create(task, data, user)
