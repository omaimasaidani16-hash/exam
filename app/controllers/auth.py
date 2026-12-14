from app.interfaces.services import IAuthService
from app.models import User
from app.schemas.user import Token, UserCreate


class AuthController:
    def __init__(self, service: IAuthService) -> None:
        self.service = service

    def signup(self, data: UserCreate) -> User:
        return self.service.signup(data)

    def login(self, email: str, password: str) -> Token:
        return Token(access_token=self.service.login(email, password))
