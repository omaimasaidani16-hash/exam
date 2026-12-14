from pydantic import Field, field_validator

from app.models.enums import Role
from app.schemas.common import DbId, InputModel, NonEmptyStr, OutputModel, UtcDatetime


class ProjectCreate(InputModel):
    name: NonEmptyStr = Field(max_length=150)
    description: str = ""


class ProjectUpdate(InputModel):
    """PUT : seuls les champs envoyés sont modifiés."""

    name: NonEmptyStr | None = Field(default=None, max_length=150)
    description: str | None = None

    @field_validator("name", "description")
    @classmethod
    def not_null(cls, value):
        if value is None:
            raise ValueError("ce champ ne peut pas être null")
        return value


class MemberCreate(InputModel):
    user_id: DbId
    role: Role

    @field_validator("role")
    @classmethod
    def not_owner(cls, value: Role) -> Role:
        if value is Role.OWNER:
            raise ValueError("un projet n'a qu'un seul propriétaire : contributor ou visitor")
        return value


class MemberRead(OutputModel):
    user_id: int
    role: Role


class ProjectRead(OutputModel):
    id: int
    name: str
    description: str
    created_at: UtcDatetime


class ProjectDetail(ProjectRead):
    members: list[MemberRead]
