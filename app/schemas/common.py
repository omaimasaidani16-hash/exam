from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Annotated

from fastapi import Query
from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints


def _as_utc(value: datetime) -> datetime:
    # SQLite ne conserve pas le fuseau : les dates stockées sont en UTC.
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


UtcDatetime = Annotated[datetime, AfterValidator(_as_utc)]
NonEmptyStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


# Borne haute : au-delà, SQLite ne sait pas représenter l'entier (erreur 500).
DbId = Annotated[int, Field(ge=1, le=2**63 - 1)]


@dataclass
class Pagination:
    """Paramètres communs aux listes : ?limit=20&offset=0."""

    limit: Annotated[int, Query(ge=1, le=100, description="Nombre maximal d'éléments")] = 20
    offset: Annotated[int, Query(ge=0, le=1_000_000, description="Nombre d'éléments à ignorer")] = 0


class ErrorMessage(BaseModel):
    detail: str


class InputModel(BaseModel):
    """Les champs inconnus (author_id, created_at...) sont refusés avec un 422."""

    model_config = ConfigDict(extra="forbid")


class OutputModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)
