"""Habit models for TickTick."""

from typing import Any


class Habit:
    """Habit Class for TickTick."""

    def __init__(
        self,
        id: str | None = None,
        name: str | None = None,
        iconRes: str | None = None,
        color: str | None = None,
        sortOrder: int | None = None,
        status: int | None = None,
        encouragement: str | None = None,
        totalCheckIns: int | None = None,
        type: str | None = None,
        goal: float | None = None,
        step: float | None = None,
        unit: str | None = None,
        repeatRule: str | None = None,
        reminders: list[str] | None = None,
        sectionId: str | None = None,
        targetDays: int | None = None,
        targetStartDate: int | None = None,
        completedCycles: int | None = None,
        style: int | None = None,
    ) -> None:
        """Initialize a Habit object."""
        self.id = id
        self.name = name
        self.iconRes = iconRes
        self.color = color
        self.sortOrder = sortOrder
        self.status = status
        self.encouragement = encouragement
        self.totalCheckIns = totalCheckIns
        self.type = type
        self.goal = goal
        self.step = step
        self.unit = unit
        self.repeatRule = repeatRule
        self.reminders = reminders if reminders else []
        self.sectionId = sectionId
        self.targetDays = targetDays
        self.targetStartDate = targetStartDate
        self.completedCycles = completedCycles
        self.style = style

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "Habit":
        """Create a Habit instance from a dictionary."""
        return Habit(
            id=data.get("id"),
            name=data.get("name"),
            iconRes=data.get("iconRes"),
            color=data.get("color"),
            sortOrder=data.get("sortOrder"),
            status=data.get("status"),
            encouragement=data.get("encouragement"),
            totalCheckIns=data.get("totalCheckIns"),
            type=data.get("type"),
            goal=data.get("goal"),
            step=data.get("step"),
            unit=data.get("unit"),
            repeatRule=data.get("repeatRule"),
            reminders=data.get("reminders", []),
            sectionId=data.get("sectionId"),
            targetDays=data.get("targetDays"),
            targetStartDate=data.get("targetStartDate"),
            completedCycles=data.get("completedCycles"),
            style=data.get("style"),
        )

    def to_dict(self) -> dict[str, Any]:
        """Convert this Habit to a dictionary."""
        d = {
            "id": self.id,
            "name": self.name,
            "iconRes": self.iconRes,
            "color": self.color,
            "sortOrder": self.sortOrder,
            "status": self.status,
            "encouragement": self.encouragement,
            "totalCheckIns": self.totalCheckIns,
            "type": self.type,
            "goal": self.goal,
            "step": self.step,
            "unit": self.unit,
            "repeatRule": self.repeatRule,
            "reminders": self.reminders,
            "sectionId": self.sectionId,
            "targetDays": self.targetDays,
            "targetStartDate": self.targetStartDate,
            "completedCycles": self.completedCycles,
            "style": self.style,
        }
        return {k: v for k, v in d.items() if v is not None}


class HabitSection:
    """Habit Section class."""

    def __init__(
        self,
        id: str | None = None,
        name: str | None = None,
        sortOrder: int | None = None,
    ) -> None:
        """Initialize a HabitSection."""
        self.id = id
        self.name = name
        self.sortOrder = sortOrder

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "HabitSection":
        """Create a HabitSection instance from a dictionary."""
        return HabitSection(
            id=data.get("id"),
            name=data.get("name"),
            sortOrder=data.get("sortOrder"),
        )


class HabitCheckin:
    """Habit Check-in data."""

    def __init__(
        self,
        habitId: str,
        checkinStamp: int | None = None,
        opTime: str | None = None,
        status: int = 0,
        goal: float | None = None,
        value: float | None = None,
    ) -> None:
        """Initialize a HabitCheckin."""
        self.habitId = habitId
        self.checkinStamp = checkinStamp
        self.opTime = opTime
        self.status = status
        self.goal = goal
        self.value = value

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "HabitCheckin":
        """Create a HabitCheckin instance from a dictionary."""
        return HabitCheckin(
            habitId=data.get("habitId", ""),
            checkinStamp=data.get("checkinStamp"),
            opTime=data.get("opTime"),
            status=data.get("status", 0),
            goal=data.get("goal"),
            value=data.get("value"),
        )

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        d = {
            "habitId": self.habitId,
            "checkinStamp": self.checkinStamp,
            "opTime": self.opTime,
            "status": self.status,
            "goal": self.goal,
            "value": self.value,
        }
        return {k: v for k, v in d.items() if v is not None}
