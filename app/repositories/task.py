from collections.abc import Sequence

from sqlalchemy import select

from app.models import Task, TaskStatus
from app.repositories.base import BaseRepository


class TaskRepository(BaseRepository):
    def get(self, task_id: int) -> Task | None:
        return self.db.get(Task, task_id)

    def list_for_project(
        self, project_id: int, limit: int, offset: int, status: TaskStatus | None = None
    ) -> Sequence[Task]:
        query = select(Task).where(Task.project_id == project_id)
        if status is not None:
            query = query.where(Task.status == status)
        return self.db.scalars(query.order_by(Task.id).limit(limit).offset(offset)).all()

    def add(self, task: Task) -> Task:
        return self._persist(task)

    def save(self, task: Task) -> Task:
        return self._persist(task)

    def delete(self, task: Task) -> None:
        self._remove(task)
