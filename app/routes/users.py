from typing import Annotated

from fastapi import APIRouter, Depends, Path

from app.controllers.user import UserController
from app.dependencies.auth import get_current_user
from app.dependencies.providers import get_user_controller
from app.routes.docs import errors
from app.schemas.user import UserRead

router = APIRouter(prefix="/users", tags=["Utilisateurs"], dependencies=[Depends(get_current_user)])


@router.get(
    "/{id}",
    response_model=UserRead,
    summary="Consulter un utilisateur",
    responses=errors(401, 404),
)
def get_user(
    id: Annotated[int, Path(ge=1, le=2**63 - 1)],
    controller: Annotated[UserController, Depends(get_user_controller)],
):
    return controller.get(id)
