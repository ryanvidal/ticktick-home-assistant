"""ProjectGroup model for TickTick."""

from typing import Any


class ProjectGroup:
    """ProjectGroup Class for TickTick."""

    def __init__(
        self,
        id: str | None = None,
        name: str | None = None,
        sortOrder: int | None = None,
        showAll: bool | None = None,
    ) -> None:
        """Initialize a ProjectGroup object."""
        self.id = id
        self.name = name
        self.sortOrder = sortOrder
        self.showAll = showAll

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "ProjectGroup":
        """Create a ProjectGroup instance from a dictionary."""
        return ProjectGroup(
            id=data.get("id"),
            name=data.get("name"),
            sortOrder=data.get("sortOrder"),
            showAll=data.get("showAll"),
        )

    def to_dict(self) -> dict[str, Any]:
        """Convert this ProjectGroup to a dictionary."""
        d = {
            "id": self.id,
            "name": self.name,
            "sortOrder": self.sortOrder,
            "showAll": self.showAll,
        }
        return {k: v for k, v in d.items() if v is not None}
