"""Description des réponses d'erreur affichées dans Swagger."""

from app.schemas.common import ErrorMessage

_DESCRIPTIONS = {
    401: "Non authentifié",
    403: "Rôle insuffisant sur le projet",
    404: "Ressource absente ou inaccessible",
    409: "Conflit avec l'état actuel",
}


def errors(*codes: int) -> dict:
    return {code: {"model": ErrorMessage, "description": _DESCRIPTIONS[code]} for code in codes}
