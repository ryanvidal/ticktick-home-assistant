from datetime import date, datetime, time, timezone
from enum import Enum
import inspect
import json
from zoneinfo import ZoneInfo

from .check_list_item import CheckListItem, TaskStatus


class TaskPriority(Enum):
    """Enum for a Task priority."""

    NONE = 0
    LOW = 1
    MEDIUM = 3
    HIGH = 5


class Task(CheckListItem):
    """Task Class for TickTick.

    Attributes:
        items   Subtasks of Task.

    """

    def __init__(
        self,
        projectId: str,
        title: str,
        id: str | None = None,
        desc: str | None = None,
        content: str | None = None,
        priority: TaskPriority | None = None,
        sortOrder: int | None = None,
        isAllDay: bool | None = None,
        ### TIME ###
        startDate: datetime | None = None,
        dueDate: datetime | None = None,
        completedTime: datetime | None = None,
        timeZone: str | None = None,  # Example "America/Los_Angeles"
        ### TIME ###
        reminders: list[str]
        | None = None,  # Example [ "TRIGGER:P0DT9H0M0S", "TRIGGER:PT0S" ]
        repeatFlag: str | None = None,  # Example "RRULE:FREQ=DAILY;INTERVAL=1"
        repeatFrom: str | None = None,  # Recurrence mode: "0", "1", "2"
        status: TaskStatus | None = None,
        items: list[CheckListItem] | None = None,
        tags: list[str] | None = None,
        parentId: str | None = None,
        kind: str | None = None,
        assigneeUsername: str | None = None,
        focusSummaries: list[dict] | None = None,
    ) -> None:
        """Initialize a Task object."""
        CheckListItem.__init__(
            self,
            id,
            title,
            sortOrder,
            isAllDay,
            startDate,
            completedTime,
            timeZone,
            status,
        )
        self.projectId = projectId
        self.content = content
        self.desc = desc
        self.dueDate = dueDate
        self.items = items if items else []
        self.priority = priority
        self.reminders = reminders if reminders else []
        self.repeatFlag = repeatFlag
        self.repeatFrom = repeatFrom
        self.tags = tags if tags else []
        self.parentId = parentId
        self.kind = kind
        self.assigneeUsername = assigneeUsername
        self.focusSummaries = focusSummaries if focusSummaries else []

    def to_dict(self) -> dict:
        """Convert Task to dictionary for serialization."""

        def _handle_datetime(value):
            if isinstance(value, datetime):
                aware_dt = value
                if aware_dt.tzinfo is None:
                    if self.timeZone:
                        try:
                            aware_dt = aware_dt.replace(tzinfo=ZoneInfo(self.timeZone))
                        except Exception:
                            aware_dt = aware_dt.replace(tzinfo=timezone.utc)
                    else:
                        try:
                            from homeassistant.util import dt as dt_util
                            aware_dt = aware_dt.replace(tzinfo=dt_util.get_default_time_zone())
                        except Exception:
                            aware_dt = aware_dt.replace(tzinfo=timezone.utc)
                return aware_dt.strftime("%Y-%m-%dT%H:%M:%S%z")

            if isinstance(value, date):
                # Date object without time (e.g. from Home Assistant TodoItem with due_date)
                tz = None
                if self.timeZone:
                    try:
                        tz = ZoneInfo(self.timeZone)
                    except Exception:
                        tz = timezone.utc
                else:
                    try:
                        from homeassistant.util import dt as dt_util
                        tz = dt_util.get_default_time_zone()
                    except Exception:
                        tz = timezone.utc
                aware_dt = datetime.combine(value, time.min, tzinfo=tz)
                return aware_dt.strftime("%Y-%m-%dT%H:%M:%S%z")

            if isinstance(value, str):
                s = value.strip()
                if len(s) >= 6 and s[-3] == ":" and (s[-6] in ("+", "-")):
                    return s[:-3] + s[-2:]
                return s

            if isinstance(value, Enum):
                return value.value
            return value

        def filter_none(d):
            return {
                k: _handle_datetime(v)
                for k, v in d.items()
                if v is not None and v != []
            }

        d = filter_none(self.__dict__)

        # If dueDate or startDate is date-only and isAllDay was not explicitly specified, default isAllDay to True
        if "isAllDay" not in d:
            if (isinstance(self.dueDate, date) and not isinstance(self.dueDate, datetime)) or (
                isinstance(self.startDate, date) and not isinstance(self.startDate, datetime)
            ):
                d["isAllDay"] = True

        # Convert nested checklist items to plain dicts
        if "items" in d and isinstance(d["items"], list):
            def item_to_dict(item):
                if hasattr(item, "to_dict"):
                    di = item.to_dict()
                else:
                    di = filter_none(item.__dict__)
                if "status" in di:
                    di["status"] = 1 if int(di["status"]) else 0
                return di
            d["items"] = [item_to_dict(i) for i in d["items"]]

        # Handle task status domain: Normal: 0, Completed: 2, Abandoned: -1
        if "status" in d:
            status_int = int(d["status"])
            if status_int == -1:
                d["status"] = -1
            elif status_int in (1, 2, TaskStatus.COMPLETED):
                d["status"] = 2
            else:
                d["status"] = 0

        return d

    def toJSON(self):
        """Serialize Task to json."""
        return json.dumps(self.to_dict(), sort_keys=True)

    @classmethod
    def get_arg_names(cls) -> list[str]:
        """Dynamically retrieve the names of parameters from the __init__ method for a service."""
        sig = inspect.signature(cls.__init__)
        return [
            param_name
            for param_name, param in sig.parameters.items()
            if param_name not in ("self", "id")
        ]

    @staticmethod
    def from_dict(data: dict) -> "Task":
        """Create a Task instance from a dictionary."""
        status_val = data.get("status", TaskStatus.NORMAL.value)
        try:
            status_int = int(status_val) if status_val is not None else 0
            if status_int == -1:
                status = TaskStatus.ABANDONED
            elif status_int in (1, 2):
                status = TaskStatus.COMPLETED
            else:
                status = TaskStatus.NORMAL
        except (ValueError, TypeError):
            status = TaskStatus.NORMAL

        priority_val = data.get("priority", TaskPriority.NONE.value)
        try:
            priority = TaskPriority(priority_val)
        except (ValueError, KeyError):
            priority = TaskPriority.NONE

        return Task(
            projectId=data.get("projectId", ""),
            title=data.get("title", "Unnamed Task"),
            id=data.get("id"),
            desc=data.get("desc"),
            content=data.get("content"),
            priority=priority,
            sortOrder=data.get("sortOrder"),
            isAllDay=data.get("isAllDay"),
            startDate=data.get("startDate"),
            dueDate=data.get("dueDate"),
            completedTime=data.get("completedTime"),
            timeZone=data.get("timeZone"),
            reminders=data.get("reminders", []),
            repeatFlag=data.get("repeatFlag"),
            repeatFrom=data.get("repeatFrom"),
            status=status,
            items=[CheckListItem.from_dict(item) for item in data.get("items", [])]
            if data.get("items")
            else [],
            tags=data.get("tags", []),
            parentId=data.get("parentId"),
            kind=data.get("kind"),
            assigneeUsername=data.get("assigneeUsername"),
            focusSummaries=data.get("focusSummaries", []),
        )
