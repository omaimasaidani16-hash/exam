from app.core.exceptions import NotFoundError
from app.interfaces.repositories import IUserRepository
from app.models import User


class UserService:
    def __init__(self, users: IUserRepository) -> None:
        self.users = users

    def get(self, user_id: int) -> User:
        user = self.users.get(user_id)
        if user is None:
            raise NotFoundError("Utilisateur introuvable")
        return user
