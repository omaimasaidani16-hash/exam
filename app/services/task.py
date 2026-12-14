from collections.abc import Sequence

from app.core.exceptions import ValidationError
from app.interfaces.notifier import INotifier
from app.interfaces.repositories import IProjectRepository, ITaskRepository
from app.models import Project, Task, TaskStatus
from app.schemas.common import Pagination
from app.schemas.task import TaskCreate, TaskUpdate


class TaskService:
    def __init__(
        self, tasks: ITaskRepository, projects: IProjectRepository, notifier: INotifier
    ) -> None:
        self.tasks = tasks
        self.projects = projects
        self.notifier = notifier

    def list_for_project(
        self, project: Project, page: Pagination, status: TaskStatus | None = None
    ) -> Sequence[Task]:
        return self.tasks.list_for_project(project.id, page.limit, page.offset, status)

    def create(self, project: Project, data: TaskCreate) -> Task:
        self._check_assignee(project.id, data.assignee_id)
        task = self.tasks.add(Task(project_id=project.id, **data.model_dump()))
        self._notify_assignee(task)
        return task

    def update(self, task: Task, data: TaskUpdate) -> Task:
        changes = data.model_dump(exclude_unset=True)
        self._check_assignee(task.project_id, changes.get("assignee_id"))
        previous_assignee = task.assignee_id
        for field, value in changes.items():
            setattr(task, field, value)
        task = self.tasks.save(task)
        if task.assignee_id != previous_assignee:
            self._notify_assignee(task)
        return task

    def delete(self, task: Task) -> None:
        self.tasks.delete(task)

    def _check_assignee(self, project_id: int, assignee_id: int | None) -> None:
        if assignee_id is not None and self.projects.get_member(project_id, assignee_id) is None:
            raise ValidationError("L'utilisateur assigné doit être membre du projet")

    def _notify_assignee(self, task: Task) -> None:
        if task.assignee_id is not None:
            self.notifier.notify(task.assignee_id, f"la tâche #{task.id} vous est assignée")
