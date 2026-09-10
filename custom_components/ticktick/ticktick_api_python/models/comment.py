"""Comment model for TickTick tasks."""

from typing import Any


class TaskComment:
    """TaskComment Class for TickTick."""

    def __init__(
        self,
        id: str | None = None,
        content: str | None = None,
        createdTime: str | None = None,
        creator: str | None = None,
        creatorName: str | None = None,
    ) -> None:
        """Initialize a TaskComment object."""
        self.id = id
        self.content = content
        self.createdTime = createdTime
        self.creator = creator
        self.creatorName = creatorName

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "TaskComment":
        """Create a TaskComment instance from a dictionary."""
        return TaskComment(
            id=data.get("id"),
            content=data.get("content"),
            createdTime=data.get("createdTime"),
            creator=data.get("creator"),
            creatorName=data.get("creatorName"),
        )

    def to_dict(self) -> dict[str, Any]:
        """Convert this TaskComment to a dictionary."""
        d = {
            "id": self.id,
            "content": self.content,
            "createdTime": self.createdTime,
            "creator": self.creator,
            "creatorName": self.creatorName,
        }
        return {k: v for k, v in d.items() if v is not None}
