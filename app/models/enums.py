from enum import Enum

class Role(str, Enum):
    OWNER = "owner"
    CONTRIBUTOR = "contributor"
    VISITOR = "visitor"


class TaskStatus(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"