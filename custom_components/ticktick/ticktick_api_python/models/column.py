"""Column model for TickTick Kanban boards."""

from typing import Any


class Column:
    """Column Class for TickTick Kanban."""

    def __init__(
        self,
        id: str | None = None,
        projectId: str | None = None,
        name: str | None = None,
        sortOrder: int | None = None,
    ) -> None:
        """Initialize a Column object."""
        self.id = id
        self.projectId = projectId
        self.name = name
        self.sortOrder = sortOrder

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "Column":
        """Create a Column instance from a dictionary."""
        return Column(
            id=data.get("id"),
            projectId=data.get("projectId"),
            name=data.get("name"),
            sortOrder=data.get("sortOrder"),
        )

    def to_dict(self) -> dict[str, Any]:
        """Convert this Column to a dictionary."""
        d = {
            "id": self.id,
            "projectId": self.projectId,
            "name": self.name,
            "sortOrder": self.sortOrder,
        }
        return {k: v for k, v in d.items() if v is not None}
