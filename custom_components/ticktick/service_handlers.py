"""Service Handlers for TickTick Integration."""

from collections.abc import Awaitable, Callable
from datetime import datetime
import logging
from typing import Any, TypeVar
from zoneinfo import ZoneInfo

from custom_components.ticktick.ticktick_api_python.models.project import Project
from custom_components.ticktick.ticktick_api_python.models.task import (
    Task,
    TaskPriority,
    TaskStatus,
)

from homeassistant.core import ServiceCall
from homeassistant.util import dt as dt_util

from .const import COLUMN_ID, HABIT_ID, PROJECT_ID, TASK_ID
from .ticktick_api_python.ticktick_api import TickTickAPIClient

_LOGGER = logging.getLogger(__name__)


# =========================================================================
# Task Scope Handlers
# =========================================================================

async def handle_get_task(client: TickTickAPIClient) -> Callable:
    """Return a handler function for the 'get_task' endpoint."""
    return await _create_handler(client.get_task, PROJECT_ID, TASK_ID)


async def handle_create_task(client: TickTickAPIClient) -> Callable:
    """Return a handler function for the 'create_task' endpoint."""
    return await _create_handler(client.create_task, *(Task.get_arg_names()), type=Task)


async def handle_complete_task(client: TickTickAPIClient) -> Callable:
    """Return a handler function for the 'complete_task' endpoint."""
    return await _create_handler(client.complete_task, PROJECT_ID, TASK_ID)


async def handle_complete_multiple_tasks(client: TickTickAPIClient) -> Callable:
    """Return a handler function for completing multiple tasks."""
    async def handler(call: ServiceCall) -> dict[str, Any]:
        task_ids = call.data.get("taskIds", [])
        project_id = call.data.get(PROJECT_ID)
        if isinstance(task_ids, str):
            task_ids = [t.strip() for t in task_ids.split(",") if t.strip()]
        try:
            res = await client.complete_multiple_tasks(task_ids, project_id)
            return {"data": res}
        except Exception as e:
            return {"error": str(e)}

    return handler


async def handle_delete_task(client: TickTickAPIClient) -> Callable:
    """Return a handler function for the 'delete_task' endpoint."""
    return await _create_handler(client.delete_task, PROJECT_ID, TASK_ID)


async def handle_update_task(client: TickTickAPIClient) -> Callable:
    """Return a handler function for the 'update_task' endpoint."""

    async def handler(call: ServiceCall) -> dict[str, Any]:
        """Handle the update_task service call."""
        project_id = call.data.get(PROJECT_ID)
        task_id = call.data.get(TASK_ID)

        if not project_id or not task_id:
            return {"error": f"Both {PROJECT_ID} and {TASK_ID} are required"}

        try:
            # First, get the existing task
            existing_task_response = await client.get_task(project_id, task_id, returnAsJson=True)

            # Create a Task object from the existing task data
            existing_task = Task.from_dict(existing_task_response)
            _LOGGER.debug("Retrieved existing task: %s", existing_task.title)

            # Update fields that are provided in the service call
            if "title" in call.data:
                existing_task.title = call.data.get("title")

            # Handle both desc and content fields
            if "content" in call.data and "desc" in call.data:
                existing_task.content = call.data.get("content")
                existing_task.desc = call.data.get("desc")
            elif "content" in call.data:
                existing_task.content = call.data.get("content")
            elif "desc" in call.data:
                existing_task.content = call.data.get("desc")
                existing_task.desc = call.data.get("desc")

            if "dueDate" in call.data:
                due_date = call.data.get("dueDate")
                time_zone = call.data.get("timeZone")
                existing_task.dueDate = _sanitize_date(due_date, time_zone)

            if "startDate" in call.data:
                start_date = call.data.get("startDate")
                time_zone = call.data.get("timeZone")
                existing_task.startDate = _sanitize_date(start_date, time_zone)

            if "isAllDay" in call.data:
                existing_task.isAllDay = call.data.get("isAllDay")

            if "repeatFlag" in call.data:
                existing_task.repeatFlag = call.data.get("repeatFlag")

            if "repeatFrom" in call.data:
                existing_task.repeatFrom = str(call.data.get("repeatFrom"))

            if "tags" in call.data:
                tags = call.data.get("tags")
                if isinstance(tags, str):
                    tags = [t.strip() for t in tags.split(",") if t.strip()]
                existing_task.tags = tags

            if "parentId" in call.data:
                existing_task.parentId = call.data.get("parentId")

            if "status" in call.data:
                status_in = call.data.get("status")
                try:
                    s_int = int(status_in)
                    if s_int == -1:
                        existing_task.status = TaskStatus.ABANDONED
                    elif s_int in (1, 2):
                        existing_task.status = TaskStatus.COMPLETED
                    else:
                        existing_task.status = TaskStatus.NORMAL
                except (ValueError, TypeError):
                    pass

            if "reminders" in call.data:
                reminders = call.data.get("reminders")
                if reminders is not None:
                    if isinstance(reminders, list):
                        existing_task.reminders = reminders
                    else:
                        existing_task.reminders = [str(reminders)]
                else:
                    existing_task.reminders = []

            if "priority" in call.data:
                priority = call.data.get("priority")
                if isinstance(priority, str):
                    try:
                        existing_task.priority = TaskPriority[priority]
                    except KeyError:
                        _LOGGER.warning("Invalid priority value: %s. Ignoring.", priority)
                elif isinstance(priority, int):
                    try:
                        existing_task.priority = TaskPriority(priority)
                    except ValueError:
                        pass

            if "sortOrder" in call.data:
                existing_task.sortOrder = call.data.get("sortOrder")

            # Update the task in TickTick
            response = await client.update_task(existing_task, returnAsJson=True)
            return {"data": response}
        except Exception as e:
            _LOGGER.error("Error updating task: %s", str(e))
            return {"error": str(e)}

    return handler


async def handle_move_task(client: TickTickAPIClient) -> Callable:
    """Return a handler function for moving a task between projects."""

    async def handler(call: ServiceCall) -> dict[str, Any]:
        task_id = call.data.get(TASK_ID)
        from_project_id = call.data.get("fromProjectId")
        to_project_id = call.data.get("toProjectId")

        if not task_id or not from_project_id or not to_project_id:
            return {"error": "taskId, fromProjectId, and toProjectId are all required"}

        try:
            moves = [
                {
                    "taskId": task_id,
                    "fromProjectId": from_project_id,
                    "toProjectId": to_project_id,
                }
            ]
            res = await client.move_tasks(moves)
            return {"data": res}
        except Exception as e:
            return {"error": str(e)}

    return handler


async def handle_search_tasks(client: TickTickAPIClient) -> Callable:
    """Return a handler function for searching tasks."""

    async def handler(call: ServiceCall) -> dict[str, Any]:
        keywords = call.data.get("keywords")
        if not keywords:
            return {"error": "keywords parameter is required"}

        project_ids = call.data.get("projectIds")
        if isinstance(project_ids, str):
            project_ids = [p.strip() for p in project_ids.split(",") if p.strip()]

        tags = call.data.get("tags")
        if isinstance(tags, str):
            tags = [t.strip() for t in tags.split(",") if t.strip()]

        status = call.data.get("status")
        if status is not None and not isinstance(status, list):
            status = [int(status)]

        due_from = call.data.get("dueFrom")
        due_to = call.data.get("dueTo")
        time_zone = call.data.get("timeZone")

        try:
            if due_from:
                due_from = _sanitize_date(due_from, time_zone)
            if due_to:
                due_to = _sanitize_date(due_to, time_zone)

            res = await client.search_tasks(
                keywords=keywords,
                projectIds=project_ids,
                tags=tags,
                status=status,
                dueFrom=due_from,
                dueTo=due_to,
            )
            return {"data": res}
        except Exception as e:
            return {"error": str(e)}

    return handler


async def handle_batch_tasks(client: TickTickAPIClient) -> Callable:
    """Return a handler function for batch creating and updating tasks."""

    async def handler(call: ServiceCall) -> dict[str, Any]:
        add_tasks = call.data.get("add")
        update_tasks = call.data.get("update")
        try:
            res = await client.batch_tasks(add_tasks=add_tasks, update_tasks=update_tasks)
            return {"data": res}
        except Exception as e:
            return {"error": str(e)}

    return handler


# =========================================================================
# Project Scope Handlers
# =========================================================================

async def handle_get_projects(client: TickTickAPIClient) -> Callable:
    """Return a handler function for the 'get_projects' endpoint."""
    return await _create_handler(client.get_projects)


async def handle_get_project(client: TickTickAPIClient) -> Callable:
    """Return a handler function for getting a single project."""
    return await _create_handler(client.get_project, PROJECT_ID)


async def handle_get_detailed_project(client: TickTickAPIClient) -> Callable:
    """Return a handler function for getting a project with tasks and columns."""

    async def handler(call: ServiceCall) -> dict[str, Any]:
        project_id = call.data.get(PROJECT_ID)
        if not project_id:
            return {"error": f"{PROJECT_ID} is required"}
        try:
            project_with_tasks = await client.get_project_with_tasks(project_id)
            return {
                "project": project_with_tasks.project.to_dict() if project_with_tasks.project else None,
                "tasks": [t.to_dict() for t in project_with_tasks.tasks],
                "columns": [c.to_dict() for c in project_with_tasks.columns],
            }
        except Exception as e:
            return {"error": str(e)}

    return handler


async def handle_create_project(client: TickTickAPIClient) -> Callable:
    """Return a handler function for creating a project."""

    async def handler(call: ServiceCall) -> dict[str, Any]:
        name = call.data.get("name")
        if not name:
            return {"error": "name is required to create a project"}
        project_data = {
            "name": name,
            "color": call.data.get("color"),
            "sortOrder": call.data.get("sortOrder"),
            "viewMode": call.data.get("viewMode"),
            "kind": call.data.get("kind"),
        }
        filtered = {k: v for k, v in project_data.items() if v is not None}
        try:
            res = await client.create_project(filtered, returnAsJson=True)
            return {"data": res}
        except Exception as e:
            return {"error": str(e)}

    return handler


async def handle_update_project(client: TickTickAPIClient) -> Callable:
    """Return a handler function for updating a project."""

    async def handler(call: ServiceCall) -> dict[str, Any]:
        project_id = call.data.get(PROJECT_ID)
        if not project_id:
            return {"error": f"{PROJECT_ID} is required"}
        project_data = {
            "name": call.data.get("name"),
            "color": call.data.get("color"),
            "sortOrder": call.data.get("sortOrder"),
            "viewMode": call.data.get("viewMode"),
            "kind": call.data.get("kind"),
        }
        filtered = {k: v for k, v in project_data.items() if v is not None}
        try:
            res = await client.update_project(project_id, filtered, returnAsJson=True)
            return {"data": res}
        except Exception as e:
            return {"error": str(e)}

    return handler


async def handle_delete_project(client: TickTickAPIClient) -> Callable:
    """Return a handler function for deleting a project."""
    return await _create_handler(client.delete_project, PROJECT_ID)


# =========================================================================
# Tag Scope Handlers
# =========================================================================

async def handle_get_tags(client: TickTickAPIClient) -> Callable:
    """Return a handler function for getting user tags."""

    async def handler(call: ServiceCall) -> dict[str, Any]:
        try:
            tags = await client.get_tags()
            return {"tags": [t.to_dict() for t in tags]}
        except Exception as e:
            return {"error": str(e)}

    return handler


async def handle_create_tag(client: TickTickAPIClient) -> Callable:
    """Return a handler function for creating a tag."""

    async def handler(call: ServiceCall) -> dict[str, Any]:
        name = call.data.get("name")
        if not name:
            return {"error": "name is required to create a tag"}
        label = call.data.get("label")
        color = call.data.get("color")
        try:
            tag = await client.create_tag(name=name, label=label, color=color)
            return {"data": tag.to_dict()}
        except Exception as e:
            return {"error": str(e)}

    return handler


# =========================================================================
# Habit Scope Handlers
# =========================================================================

async def handle_get_habits(client: TickTickAPIClient) -> Callable:
    """Return a handler function for getting user habits."""

    async def handler(call: ServiceCall) -> dict[str, Any]:
        try:
            habits = await client.get_habits()
            return {"habits": habits}
        except Exception as e:
            return {"error": str(e)}

    return handler


async def handle_checkin_habit(client: TickTickAPIClient) -> Callable:
    """Return a handler function for checking in a habit."""

    async def handler(call: ServiceCall) -> dict[str, Any]:
        habit_id = call.data.get(HABIT_ID)
        if not habit_id:
            return {"error": f"{HABIT_ID} is required"}
        checkin_data: dict[str, Any] = {}
        if "status" in call.data:
            checkin_data["status"] = call.data.get("status")
        if "goal" in call.data:
            checkin_data["goal"] = call.data.get("goal")
        if "value" in call.data:
            checkin_data["value"] = call.data.get("value")
        if "checkinStamp" in call.data:
            checkin_data["checkinStamp"] = call.data.get("checkinStamp")
        try:
            res = await client.checkin_habit(habit_id, checkin_data)
            return {"data": res}
        except Exception as e:
            return {"error": str(e)}

    return handler


# =========================================================================
# Internal Helper Functions
# =========================================================================

T = TypeVar("T")


async def _create_handler(
    client_method: Callable[..., Awaitable[Any]],
    *arg_names: str,
    type: type[T] | None = None,
) -> Callable:
    """Create a reusable handler function for TickTick API endpoints."""

    async def handler(call: ServiceCall) -> dict[str, Any]:
        """Return a generic handler for TickTick API endpoints."""
        args = {arg: call.data.get(arg) for arg in arg_names}
        try:
            if type == Task:
                time_zone = args.get("timeZone")
                if "dueDate" in args and args["dueDate"]:
                    args["dueDate"] = _sanitize_date(args["dueDate"], time_zone)
                if "startDate" in args and args["startDate"]:
                    args["startDate"] = _sanitize_date(args["startDate"], time_zone)
                if "priority" in args and isinstance(args["priority"], str):
                    try:
                        args["priority"] = TaskPriority[args["priority"]]
                    except Exception:
                        args["priority"] = None
                if "tags" in args and isinstance(args["tags"], str):
                    args["tags"] = [t.strip() for t in args["tags"].split(",") if t.strip()]
                instance = type(**args)
                response = await client_method(instance, returnAsJson=True)
            else:
                response = await client_method(**args, returnAsJson=True)

            return {"data": response}
        except Exception as e:
            return {"error": str(e)}

    return handler


def _sanitize_date(date: Any, timeZone: str | None) -> str:
    """Sanitize a date value to the format expected by TickTick API."""
    if date is None:
        return ""

    if isinstance(date, datetime):
        aware_dt = date
        if aware_dt.tzinfo is None:
            zone_info = ZoneInfo(timeZone) if timeZone else dt_util.get_default_time_zone()
            aware_dt = aware_dt.replace(tzinfo=zone_info)
        return aware_dt.strftime("%Y-%m-%dT%H:%M:%S%z")

    date_str = str(date).strip()
    if not date_str:
        return ""

    parsed_dt = None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            parsed_dt = datetime.strptime(date_str, fmt)
            break
        except ValueError:
            continue

    if parsed_dt is None:
        try:
            parsed_dt = datetime.fromisoformat(date_str)
        except ValueError as err:
            _LOGGER.error("Failed to parse date string '%s': %s", date_str, err)
            raise ValueError(f"Invalid date format: '{date_str}'") from err

    if parsed_dt.tzinfo is None:
        zone_info = ZoneInfo(timeZone) if timeZone else dt_util.get_default_time_zone()
        parsed_dt = parsed_dt.replace(tzinfo=zone_info)

    return parsed_dt.strftime("%Y-%m-%dT%H:%M:%S%z")
