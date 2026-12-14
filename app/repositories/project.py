from collections.abc import Sequence

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import ConflictError
from app.models import Project, ProjectMember, Task
from app.repositories.base import BaseRepository


class ProjectRepository(BaseRepository):
    def get(self, project_id: int) -> Project | None:
        return self.db.get(Project, project_id)

    def list_for_user(
        self, user_id: int, limit: int, offset: int, member_id: int | None = None
    ) -> Sequence[Project]:
        """Projets de l'utilisateur ; member_id restreint à ceux partagés avec ce membre."""
        query = select(Project).join(ProjectMember).where(ProjectMember.user_id == user_id)
        if member_id is not None:
            shared = select(ProjectMember.project_id).where(ProjectMember.user_id == member_id)
            query = query.where(Project.id.in_(shared))
        return self.db.scalars(query.order_by(Project.id).limit(limit).offset(offset)).all()

    def add(self, project: Project) -> Project:
        return self._persist(project)

    def save(self, project: Project) -> Project:
        return self._persist(project)

    def delete(self, project: Project) -> None:
        self._remove(project)

    def get_member(self, project_id: int, user_id: int) -> ProjectMember | None:
        return self.db.get(ProjectMember, (project_id, user_id))

    def add_member(self, member: ProjectMember) -> ProjectMember:
        try:
            return self._persist(member)
        except IntegrityError:
            self.db.rollback()
            raise ConflictError("Cet utilisateur est déjà membre du projet")

    def remove_member(self, member: ProjectMember) -> None:
        """Retire le membre et désassigne ses tâches dans la même transaction."""
        self.db.execute(
            update(Task)
            .where(Task.project_id == member.project_id, Task.assignee_id == member.user_id)
            .values(assignee_id=None)
        )
        self._remove(member)
