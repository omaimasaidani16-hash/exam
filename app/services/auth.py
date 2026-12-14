from app.core.exceptions import AuthenticationError, ConflictError
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.interfaces.repositories import IUserRepository
from app.models import User
from app.schemas.user import UserCreate


class AuthService:
    def __init__(self, users: IUserRepository) -> None:
        self.users = users

    def signup(self, data: UserCreate) -> User:
        email = data.email.lower()
        if self.users.get_by_email(email):
            raise ConflictError("Cet email est déjà utilisé")
        user = User(email=email, name=data.name, password_hash=hash_password(data.password))
        return self.users.add(user)

    def login(self, email: str, password: str) -> str:
        user = self.users.get_by_email(email.strip().lower())
        if user is None or not verify_password(password, user.password_hash):
            raise AuthenticationError("Email ou mot de passe incorrect")
        return create_access_token(user.id)

    def get_user_from_token(self, token: str) -> User:
        user_id = decode_access_token(token)
        user = self.users.get(user_id) if user_id is not None else None
        if user is None:
            raise AuthenticationError("Jeton invalide ou expiré")
        return user
