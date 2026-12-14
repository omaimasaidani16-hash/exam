from collections.abc import Sequence

from app.interfaces.repositories import ICommentRepository
from app.models import Comment, Task, User
from app.schemas.comment import CommentCreate
from app.schemas.common import Pagination


class CommentService:
    def __init__(self, comments: ICommentRepository) -> None:
        self.comments = comments

    def list_for_task(self, task: Task, page: Pagination) -> Sequence[Comment]:
        return self.comments.list_for_task(task.id, page.limit, page.offset)

    def create(self, task: Task, data: CommentCreate, author: User) -> Comment:
        # L'auteur vient du jeton et la date du modèle : jamais du client.
        return self.comments.add(
            Comment(content=data.content, task_id=task.id, author_id=author.id)
        )
