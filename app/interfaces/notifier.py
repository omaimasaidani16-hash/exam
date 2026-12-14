from typing import Protocol


class INotifier(Protocol):
    def notify(self, user_id: int, message: str) -> None: ...
