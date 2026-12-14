from pydantic import EmailStr, Field

from app.schemas.common import InputModel, NonEmptyStr, OutputModel, UtcDatetime


class UserCreate(InputModel):
    email: EmailStr
    name: NonEmptyStr = Field(max_length=100)
    password: str = Field(min_length=8, max_length=128)


class UserLogin(InputModel):
    email: EmailStr
    password: str


class UserRead(OutputModel):
    id: int
    email: EmailStr
    name: str
    created_at: UtcDatetime


class Token(OutputModel):
    access_token: str
    token_type: str = "bearer"
