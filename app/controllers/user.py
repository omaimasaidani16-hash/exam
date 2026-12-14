from app.interfaces.services import IUserService
from app.models import User


class UserController:
    def __init__(self, service: IUserService) -> None:
        self.service = service

    def get(self, user_id: int) -> User:
        return self.service.get(user_id)
