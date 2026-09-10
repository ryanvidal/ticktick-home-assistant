"""Tag model for TickTick."""

from typing import Any


class Tag:
    """Tag Class for TickTick."""

    def __init__(
        self,
        name: str,
        label: str | None = None,
        sortOrder: int | None = None,
        color: str | None = None,
        type: int | None = None,
    ) -> None:
        """Initialize a Tag object."""
        self.name = name
        self.label = label if label is not None else name
        self.sortOrder = sortOrder
        self.color = color
        self.type = type

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "Tag":
        """Create a Tag instance from a dictionary."""
        return Tag(
            name=data["name"],
            label=data.get("label"),
            sortOrder=data.get("sortOrder"),
            color=data.get("color"),
            type=data.get("type"),
        )

    def to_dict(self) -> dict[str, Any]:
        """Convert this Tag to a dictionary."""
        d = {
            "name": self.name,
            "label": self.label,
            "sortOrder": self.sortOrder,
            "color": self.color,
            "type": self.type,
        }
        return {k: v for k, v in d.items() if v is not None}
