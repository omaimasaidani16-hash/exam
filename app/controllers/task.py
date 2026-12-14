from collections.abc import Sequence

from app.interfaces.services import ITaskService
from app.models import Project, Task, TaskStatus
from app.schemas.common import Pagination
from app.schemas.task import TaskCreate, TaskUpdate


class TaskController:
    def __init__(self, service: ITaskService) -> None:
        self.service = service

    def list(self, project: Project, page: Pagination, status: TaskStatus | None) -> Sequence[Task]:
        return self.service.list_for_project(project, page, status)

    def create(self, project: Project, data: TaskCreate) -> Task:
        return self.service.create(project, data)

    def update(self, task: Task, data: TaskUpdate) -> Task:
        return self.service.update(task, data)

    def delete(self, task: Task) -> None:
        self.service.delete(task)
