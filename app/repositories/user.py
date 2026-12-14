from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import ConflictError
from app.models import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository):
    def get(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))

    def add(self, user: User) -> User:
        try:
            return self._persist(user)
        except IntegrityError:  # deux inscriptions simultanées
            self.db.rollback()
            raise ConflictError("Cet email est déjà utilisé")
