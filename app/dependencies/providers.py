"""Assemblage repositories -> services -> controllers."""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.controllers.auth import AuthController
from app.controllers.comment import CommentController
from app.controllers.project import ProjectController
from app.controllers.task import TaskController
from app.controllers.user import UserController
from app.core.database import get_db
from app.repositories.comment import CommentRepository
from app.repositories.project import ProjectRepository
from app.repositories.task import TaskRepository
from app.repositories.user import UserRepository
from app.services.auth import AuthService
from app.services.comment import CommentService
from app.services.notifier import LogNotifier
from app.services.project import ProjectService
from app.services.task import TaskService
from app.services.user import UserService

DbSession = Annotated[Session, Depends(get_db)]


def get_auth_service(db: DbSession) -> AuthService:
    return AuthService(UserRepository(db))


def get_auth_controller(
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> AuthController:
    return AuthController(service)


def get_user_controller(db: DbSession) -> UserController:
    return UserController(UserService(UserRepository(db)))


def get_project_controller(db: DbSession) -> ProjectController:
    return ProjectController(
        ProjectService(ProjectRepository(db), UserRepository(db), LogNotifier())
    )


def get_task_controller(db: DbSession) -> TaskController:
    return TaskController(TaskService(TaskRepository(db), ProjectRepository(db), LogNotifier()))


def get_comment_controller(db: DbSession) -> CommentController:
    return CommentController(CommentService(CommentRepository(db)))
