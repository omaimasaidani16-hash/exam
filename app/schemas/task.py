from pydantic import Field, field_validator

from app.models.enums import TaskStatus
from app.schemas.common import DbId, InputModel, NonEmptyStr, OutputModel


class TaskCreate(InputModel):
    title: NonEmptyStr = Field(max_length=200)
    description: str = ""
    status: TaskStatus = TaskStatus.TODO
    assignee_id: DbId | None = None


class TaskUpdate(InputModel):
    """PUT : seuls les champs envoyés sont modifiés. assignee_id: null désassigne."""

    title: NonEmptyStr | None = Field(default=None, max_length=200)
    description: str | None = None
    status: TaskStatus | None = None
    assignee_id: DbId | None = None

    @field_validator("title", "description", "status")
    @classmethod
    def not_null(cls, value):
        if value is None:
            raise ValueError("ce champ ne peut pas être null")
        return value


class TaskRead(OutputModel):
    id: int
    title: str
    description: str
    status: TaskStatus
    project_id: int
    assignee_id: int | None
