from collections.abc import Sequence

from app.interfaces.services import IProjectService
from app.models import Project, ProjectMember, User
from app.schemas.common import Pagination
from app.schemas.project import MemberCreate, ProjectCreate, ProjectUpdate


class ProjectController:
    def __init__(self, service: IProjectService) -> None:
        self.service = service

    def list(self, user: User, page: Pagination, member_id: int | None) -> Sequence[Project]:
        return self.service.list_for_user(user, page, member_id)

    def create(self, data: ProjectCreate, user: User) -> Project:
        return self.service.create(data, user)

    def update(self, project: Project, data: ProjectUpdate) -> Project:
        return self.service.update(project, data)

    def delete(self, project: Project) -> None:
        self.service.delete(project)

    def add_member(self, project: Project, data: MemberCreate) -> ProjectMember:
        return self.service.add_member(project, data)

    def remove_member(self, project: Project, user_id: int) -> None:
        self.service.remove_member(project, user_id)
