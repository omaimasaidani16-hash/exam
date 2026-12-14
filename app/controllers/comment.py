from collections.abc import Sequence

from app.interfaces.services import ICommentService
from app.models import Comment, Task, User
from app.schemas.comment import CommentCreate
from app.schemas.common import Pagination


class CommentController:
    def __init__(self, service: ICommentService) -> None:
        self.service = service

    def list(self, task: Task, page: Pagination) -> Sequence[Comment]:
        return self.service.list_for_task(task, page)

    def create(self, task: Task, data: CommentCreate, author: User) -> Comment:
        return self.service.create(task, data, author)
