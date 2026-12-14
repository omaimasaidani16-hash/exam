"""Services testés seuls : repositories et notificateur sont simulés (sans base ni HTTP)."""

from unittest.mock import Mock

import pytest

from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError, ValidationError
from app.dependencies.permissions import OWNER, WRITE, authorize
from app.models import Project, ProjectMember, Role, Task, User
from app.schemas.project import MemberCreate, ProjectCreate
from app.schemas.task import TaskCreate
from app.schemas.user import UserCreate
from app.services.auth import AuthService
from app.services.project import ProjectService
from app.services.task import TaskService


def test_inscription_avec_email_deja_pris(password):
    users = Mock()
    users.get_by_email.return_value = User(id=1)
    with pytest.raises(ConflictError):
        AuthService(users).signup(UserCreate(email="a@test.com", name="a", password=password))
    users.add.assert_not_called()


def test_createur_ajoute_comme_proprietaire():
    projects = Mock()
    ProjectService(projects, Mock(), Mock()).create(ProjectCreate(name="P"), User(id=7))
    created = projects.add.call_args.args[0]
    assert [(m.user_id, m.role) for m in created.members] == [(7, Role.OWNER)]


def test_ajout_membre_notifie():
    projects, users, notifier = Mock(), Mock(), Mock()
    projects.get_member.return_value = None
    service = ProjectService(projects, users, notifier)
    service.add_member(Project(id=1), MemberCreate(user_id=2, role=Role.VISITOR))
    notifier.notify.assert_called_once()


def test_proprietaire_non_retirable():
    projects = Mock()
    projects.get_member.return_value = ProjectMember(role=Role.OWNER)
    with pytest.raises(ConflictError):
        ProjectService(projects, Mock(), Mock()).remove_member(Project(id=1), 1)
    projects.remove_member.assert_not_called()


def test_assigne_non_membre_refuse():
    tasks, projects = Mock(), Mock()
    projects.get_member.return_value = None
    with pytest.raises(ValidationError):
        TaskService(tasks, projects, Mock()).create(
            Project(id=1), TaskCreate(title="T", assignee_id=9)
        )
    tasks.add.assert_not_called()


def test_tache_sans_assigne_non_notifiee():
    tasks, notifier = Mock(), Mock()
    tasks.add.return_value = Task(id=1, assignee_id=None)
    TaskService(tasks, Mock(), notifier).create(Project(id=1), TaskCreate(title="T"))
    notifier.notify.assert_not_called()


@pytest.mark.parametrize(
    "role,allowed,error",
    [
        (None, WRITE, NotFoundError),
        (Role.VISITOR, WRITE, ForbiddenError),
        (Role.CONTRIBUTOR, OWNER, ForbiddenError),
    ],
)
def test_autorisation_refusee(role, allowed, error):
    projects = Mock()
    projects.get_member.return_value = ProjectMember(role=role) if role else None
    with pytest.raises(error):
        authorize(projects, 1, User(id=1), allowed)
