from typing import TypeVar

from sqlalchemy.orm import Session

from app.core.database import Base

T = TypeVar("T", bound=Base)


class BaseRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def _persist(self, entity: T) -> T:
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
        return entity

    def _remove(self, entity: Base) -> None:
        self.db.delete(entity)
        self.db.commit()
