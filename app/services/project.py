from collections.abc import Sequence

from app.core.exceptions import ConflictError, NotFoundError
from app.interfaces.notifier import INotifier
from app.interfaces.repositories import IProjectRepository, IUserRepository
from app.models import Project, ProjectMember, Role, User
from app.schemas.common import Pagination
from app.schemas.project import MemberCreate, ProjectCreate, ProjectUpdate


class ProjectService:
    def __init__(
        self, projects: IProjectRepository, users: IUserRepository, notifier: INotifier
    ) -> None:
        self.projects = projects
        self.users = users
        self.notifier = notifier

    def list_for_user(
        self, user: User, page: Pagination, member_id: int | None = None
    ) -> Sequence[Project]:
        return self.projects.list_for_user(user.id, page.limit, page.offset, member_id)

    def create(self, data: ProjectCreate, owner: User) -> Project:
        project = Project(**data.model_dump())
        project.members.append(ProjectMember(user_id=owner.id, role=Role.OWNER))
        return self.projects.add(project)

    def update(self, project: Project, data: ProjectUpdate) -> Project:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(project, field, value)
        return self.projects.save(project)

    def delete(self, project: Project) -> None:
        self.projects.delete(project)

    def add_member(self, project: Project, data: MemberCreate) -> ProjectMember:
        if self.users.get(data.user_id) is None:
            raise NotFoundError("Utilisateur introuvable")
        if self.projects.get_member(project.id, data.user_id):
            raise ConflictError("Cet utilisateur est déjà membre du projet")
        member = self.projects.add_member(
            ProjectMember(project_id=project.id, user_id=data.user_id, role=data.role)
        )
        self.notifier.notify(
            data.user_id, f"vous avez été ajouté au projet #{project.id} ({data.role})"
        )
        return member

    def remove_member(self, project: Project, user_id: int) -> None:
        member = self.projects.get_member(project.id, user_id)
        if member is None:
            raise NotFoundError("Membre introuvable")
        if member.role is Role.OWNER:
            raise ConflictError("Le propriétaire ne peut pas être retiré du projet")
        self.projects.remove_member(member)
