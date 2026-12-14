from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.controllers.auth import AuthController
from app.dependencies.providers import get_auth_controller
from app.routes.docs import errors
from app.schemas.user import Token, UserCreate, UserLogin, UserRead

router = APIRouter(tags=["Authentification"])
Controller = Annotated[AuthController, Depends(get_auth_controller)]


@router.post(
    "/signup",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un compte",
    responses=errors(409),
)
def signup(data: UserCreate, controller: Controller):
    return controller.signup(data)


@router.post(
    "/login",
    response_model=Token,
    summary="Se connecter avec JSON et obtenir un jeton JWT",
    responses=errors(401),
)
def login(data: UserLogin, controller: Controller):
    return controller.login(data.email, data.password)
