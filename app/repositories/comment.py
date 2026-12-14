from collections.abc import Sequence

from sqlalchemy import select

from app.models import Comment
from app.repositories.base import BaseRepository


class CommentRepository(BaseRepository):
    def list_for_task(self, task_id: int, limit: int, offset: int) -> Sequence[Comment]:
        query = (
            select(Comment)
            .where(Comment.task_id == task_id)
            .order_by(Comment.created_at, Comment.id)
        )
        return self.db.scalars(query.limit(limit).offset(offset)).all()

    def add(self, comment: Comment) -> Comment:
        return self._persist(comment)
