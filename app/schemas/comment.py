from pydantic import Field

from app.schemas.common import InputModel, NonEmptyStr, OutputModel, UtcDatetime


class CommentCreate(InputModel):
    content: NonEmptyStr = Field(max_length=5000)


class CommentRead(OutputModel):
    id: int
    content: str
    task_id: int
    author_id: int
    created_at: UtcDatetime
