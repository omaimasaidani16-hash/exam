"""Notifications simulées : un e-mail fictif écrit dans les journaux."""

import logging

logger = logging.getLogger("notifications")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(levelname)s:     %(message)s"))
    logger.addHandler(handler)


class LogNotifier:
    def notify(self, user_id: int, message: str) -> None:
        logger.info("[e-mail fictif] destinataire=utilisateur #%s : %s", user_id, message)
