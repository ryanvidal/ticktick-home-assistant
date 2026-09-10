from enum import Enum


class ViewMode(Enum):
    """Enum for a Project view mode."""

    LIST = "list"
    KANBAN = "kanban"
    TIMELINE = "timeline"


class Kind(Enum):
    """Enum for a Project kind."""

    TASK = "TASK"
    NOTE = "NOTE"


class Permission(Enum):
    """Enum for a Project permission."""

    READ = "read"
    WRITE = "write"
    COMMENT = "comment"


class Project:
    """Project Class for TickTick."""

    def __init__(
        self,
        name: str,
        id: str | None = None,
        groupId: str | None = None,
        color: str | None = None,
        sortOrder: int | None = None,
        closed: bool | None = None,
        viewMode: ViewMode | str | None = None,
        permission: Permission | str | None = None,
        kind: Kind | str | None = Kind.TASK,
    ) -> None:
        """Initialize a Project object."""
        self.id = id
        self.groupId = groupId
        self.name = name
        self.color = color
        self.sortOrder = sortOrder
        self.closed = closed
        self.viewMode = viewMode
        self.permission = permission
        self.kind = kind

    def to_dict(self) -> dict:
        """Convert Project to a dictionary."""
        d = {
            "id": self.id,
            "groupId": self.groupId,
            "name": self.name,
            "color": self.color,
            "sortOrder": self.sortOrder,
            "closed": self.closed,
            "viewMode": self.viewMode.value if isinstance(self.viewMode, ViewMode) else self.viewMode,
            "permission": self.permission.value if isinstance(self.permission, Permission) else self.permission,
            "kind": self.kind.value if isinstance(self.kind, Kind) else self.kind,
        }
        return {k: v for k, v in d.items() if v is not None}

    def toJSON(self) -> str:
        """Serialize Project to json."""
        import json
        return json.dumps(self.to_dict(), sort_keys=True)

    @staticmethod
    def from_dict(data: dict) -> "Project":
        """Create a Project instance from a dictionary."""
        view_mode = None
        if data.get("viewMode"):
            try:
                view_mode = ViewMode(data["viewMode"])
            except ValueError:
                view_mode = data["viewMode"]

        permission = None
        if data.get("permission"):
            try:
                permission = Permission(data["permission"])
            except ValueError:
                permission = data["permission"]

        kind = None
        if data.get("kind"):
            try:
                kind = Kind(data["kind"])
            except ValueError:
                kind = data["kind"]

        return Project(
            id=data.get("id"),
            groupId=data.get("groupId"),
            name=data.get("name", "Unnamed Project"),
            color=data.get("color"),
            sortOrder=data.get("sortOrder"),
            closed=data.get("closed"),
            viewMode=view_mode,
            permission=permission,
            kind=kind,
        )
