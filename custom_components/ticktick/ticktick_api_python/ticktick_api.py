"""TickTick API Client."""

import json
from typing import Any
from aiohttp import ClientResponse, ClientSession

from custom_components.ticktick.const import (
    ADD_TASK_COMMENT,
    BATCH_TASKS,
    COMPLETE_MULTIPLE_TASKS,
    COMPLETE_TASK,
    CREATE_COLUMN,
    CREATE_PROJECT,
    CREATE_TASK,
    DELETE_COLUMN,
    DELETE_PROJECT,
    DELETE_TASK,
    DELETE_TASK_COMMENT,
    FILTER_TASKS,
    GET_COLUMNS,
    GET_COMPLETED_TASKS,
    GET_PROJECT,
    GET_PROJECT_MEMBERS,
    GET_PROJECTS,
    GET_PROJECTS_WITH_TASKS,
    GET_TASK,
    GET_UNDONE_TASKS,
    HABIT,
    HABIT_CHECKIN,
    HABIT_CHECKINS,
    HABIT_SECTIONS,
    HABITS,
    MOVE_TASK,
    PREFERENCES,
    PROJECT_GROUP,
    PROJECT_GROUPS,
    SEARCH_TASKS,
    TAGS,
    TASK_COMMENTS,
    UPDATE_COLUMN,
    UPDATE_PROJECT,
    UPDATE_TASK,
)

from .models.column import Column
from .models.habit import Habit, HabitCheckin, HabitSection
from .models.project import Kind, Project
from .models.project_group import ProjectGroup
from .models.project_with_tasks import ProjectWithTasks
from .models.tag import Tag
from .models.task import Task


class TickTickAPIClient:
    """TickTick API Client."""

    def __init__(self, access_token: str, session: ClientSession) -> None:
        """Initialize the TickTick API client."""
        self._headers = {"Authorization": f"Bearer {access_token}"}
        self._session = session

    # =========================================================================
    # Task Scope
    # =========================================================================

    async def get_task(
        self, projectId: str, taskId: str, returnAsJson: bool = False
    ) -> Task | dict[str, Any]:
        """Return a task."""
        response = await self._get(GET_TASK.format(projectId=projectId, taskId=taskId))
        if returnAsJson:
            return response
        return Task.from_dict(response)

    async def create_task(self, task: Task | dict[str, Any], returnAsJson: bool = False) -> Task | dict[str, Any]:
        """Create a task."""
        body = task.toJSON() if isinstance(task, Task) else json.dumps(task)
        response = await self._post(CREATE_TASK, body)
        if returnAsJson:
            return response
        return Task.from_dict(response)

    async def update_task(self, task: Task | dict[str, Any], returnAsJson: bool = False) -> Task | dict[str, Any]:
        """Update a task."""
        task_id = task.id if isinstance(task, Task) else task.get("id")
        body = task.toJSON() if isinstance(task, Task) else json.dumps(task)
        response = await self._post(UPDATE_TASK.format(taskId=task_id), body)
        if returnAsJson:
            return response
        return Task.from_dict(response)

    async def complete_task(self, projectId: str, taskId: str) -> Any:
        """Complete a single task."""
        return await self._post(
            COMPLETE_TASK.format(projectId=projectId, taskId=taskId)
        )

    async def complete_multiple_tasks(
        self, taskIds: list[str], projectId: str | None = None
    ) -> list[str]:
        """Complete multiple tasks (up to 50)."""
        body: dict[str, Any] = {"taskIds": taskIds}
        if projectId:
            body["projectId"] = projectId
        return await self._post(COMPLETE_MULTIPLE_TASKS, json.dumps(body))

    async def delete_task(self, projectId: str, taskId: str) -> Any:
        """Delete a task."""
        return await self._delete(
            DELETE_TASK.format(projectId=projectId, taskId=taskId)
        )

    async def move_tasks(self, moves: list[dict[str, str]]) -> list[dict[str, Any]]:
        """Move tasks between projects."""
        return await self._post(MOVE_TASK, json.dumps(moves))

    async def batch_tasks(
        self,
        add_tasks: list[dict[str, Any]] | None = None,
        update_tasks: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Batch create and update tasks."""
        body: dict[str, Any] = {}
        if add_tasks:
            body["add"] = add_tasks
        if update_tasks:
            body["update"] = update_tasks
        return await self._post(BATCH_TASKS, json.dumps(body))

    async def get_completed_tasks(
        self,
        projectIds: list[str] | None = None,
        startDate: str | None = None,
        endDate: str | None = None,
    ) -> list[dict[str, Any]]:
        """Retrieve completed tasks with optional project/date filtering."""
        body: dict[str, Any] = {}
        if projectIds:
            body["projectIds"] = projectIds
        if startDate:
            body["startDate"] = startDate
        if endDate:
            body["endDate"] = endDate
        return await self._post(GET_COMPLETED_TASKS, json.dumps(body))

    async def filter_tasks(
        self,
        projectIds: list[str] | None = None,
        startDate: str | None = None,
        endDate: str | None = None,
        priority: list[int] | None = None,
        tag: list[str] | None = None,
        kind: list[str] | None = None,
        status: list[int] | None = None,
    ) -> list[dict[str, Any]]:
        """Filter tasks with advanced criteria."""
        body: dict[str, Any] = {}
        if projectIds:
            body["projectIds"] = projectIds
        if startDate:
            body["startDate"] = startDate
        if endDate:
            body["endDate"] = endDate
        if priority is not None:
            body["priority"] = priority
        if tag:
            body["tag"] = tag
        if kind:
            body["kind"] = kind
        if status is not None:
            body["status"] = status
        return await self._post(FILTER_TASKS, json.dumps(body))

    async def get_undone_tasks(
        self,
        startDate: str,
        endDate: str,
        projectIds: list[str] | None = None,
        taskIds: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        """List undone tasks within a date range (up to 14 days)."""
        body: dict[str, Any] = {"startDate": startDate, "endDate": endDate}
        if projectIds:
            body["projectIds"] = projectIds
        if taskIds:
            body["taskIds"] = taskIds
        return await self._post(GET_UNDONE_TASKS, json.dumps(body))

    async def search_tasks(
        self,
        keywords: str,
        projectIds: list[str] | None = None,
        tags: list[str] | None = None,
        status: list[int] | None = None,
        dueFrom: str | None = None,
        dueTo: str | None = None,
    ) -> list[dict[str, Any]]:
        """Search tasks by keywords and optional filters."""
        body: dict[str, Any] = {"keywords": keywords}
        if projectIds:
            body["projectIds"] = projectIds
        if tags:
            body["tags"] = tags
        if status is not None:
            body["status"] = status
        if dueFrom:
            body["dueFrom"] = dueFrom
        if dueTo:
            body["dueTo"] = dueTo
        return await self._post(SEARCH_TASKS, json.dumps(body))

    # =========================================================================
    # Task Comments
    # =========================================================================

    async def get_task_comments(self, projectId: str, taskId: str) -> list[dict[str, Any]]:
        """Get task comments."""
        return await self._get(TASK_COMMENTS.format(projectId=projectId, taskId=taskId))

    async def add_task_comment(self, projectId: str, taskId: str, content: str) -> dict[str, Any]:
        """Add a comment to a task."""
        body = json.dumps({"content": content})
        return await self._post(ADD_TASK_COMMENT.format(projectId=projectId, taskId=taskId), body)

    async def delete_task_comment(self, projectId: str, taskId: str, commentId: str) -> Any:
        """Delete a task comment."""
        return await self._delete(
            DELETE_TASK_COMMENT.format(projectId=projectId, taskId=taskId, commentId=commentId)
        )

    # =========================================================================
    # Project Scope
    # =========================================================================

    async def get_projects(self, returnAsJson: bool = False) -> list[Project] | list[dict[str, Any]]:
        """Return a list of all projects basic information."""
        response = await self._get(GET_PROJECTS)
        if returnAsJson:
            return response

        mapped_response = [Project.from_dict(project) for project in response]
        filtered_projects = [
            project for project in mapped_response if project.kind == Kind.TASK and not project.closed
        ]
        return filtered_projects

    async def get_project(self, projectId: str, returnAsJson: bool = False) -> Project | dict[str, Any]:
        """Return basic information for a single project."""
        response = await self._get(GET_PROJECT.format(projectId=projectId))
        if returnAsJson:
            return response
        return Project.from_dict(response)

    async def get_project_with_tasks(self, projectId: str) -> ProjectWithTasks:
        """Return tasks and columns for a project."""
        response = await self._get(GET_PROJECTS_WITH_TASKS.format(projectId=projectId))
        return ProjectWithTasks.from_dict(response)

    async def get_project_members(self, projectId: str) -> list[dict[str, Any]]:
        """Return project members."""
        return await self._get(GET_PROJECT_MEMBERS.format(projectId=projectId))

    async def create_project(
        self, project: Project | dict[str, Any], returnAsJson: bool = False
    ) -> Project | dict[str, Any]:
        """Create a new project."""
        body = project.toJSON() if isinstance(project, Project) else json.dumps(project)
        response = await self._post(CREATE_PROJECT, body)
        if returnAsJson:
            return response
        return Project.from_dict(response)

    async def update_project(
        self, projectId: str, project: Project | dict[str, Any], returnAsJson: bool = False
    ) -> Project | dict[str, Any]:
        """Update a project."""
        body = project.toJSON() if isinstance(project, Project) else json.dumps(project)
        response = await self._post(UPDATE_PROJECT.format(projectId=projectId), body)
        if returnAsJson:
            return response
        return Project.from_dict(response)

    async def delete_project(self, projectId: str) -> Any:
        """Delete a project."""
        return await self._delete(DELETE_PROJECT.format(projectId=projectId))

    # =========================================================================
    # Project Groups
    # =========================================================================

    async def get_project_groups(self) -> list[dict[str, Any]]:
        """Return all project groups."""
        return await self._get(PROJECT_GROUPS)

    async def create_project_group(self, name: str) -> dict[str, Any]:
        """Create a project group."""
        return await self._post(PROJECT_GROUPS, json.dumps({"name": name}))

    async def update_project_group(self, projectGroupId: str, name: str) -> dict[str, Any]:
        """Update a project group."""
        return await self._post(PROJECT_GROUP.format(projectGroupId=projectGroupId), json.dumps({"name": name}))

    async def delete_project_group(self, projectGroupId: str) -> Any:
        """Delete a project group."""
        return await self._delete(PROJECT_GROUP.format(projectGroupId=projectGroupId))

    # =========================================================================
    # Columns (Kanban)
    # =========================================================================

    async def get_columns(self, projectId: str) -> list[Column]:
        """Return columns for a project."""
        response = await self._get(GET_COLUMNS.format(projectId=projectId))
        return [Column.from_dict(col) for col in response]

    async def create_column(self, projectId: str, name: str) -> Column:
        """Create a Kanban column."""
        response = await self._post(
            CREATE_COLUMN.format(projectId=projectId), json.dumps({"name": name})
        )
        return Column.from_dict(response)

    async def update_column(self, projectId: str, columnId: str, name: str) -> Column:
        """Update a Kanban column."""
        response = await self._post(
            UPDATE_COLUMN.format(projectId=projectId, columnId=columnId),
            json.dumps({"name": name}),
        )
        return Column.from_dict(response)

    async def delete_column(self, projectId: str, columnId: str) -> Any:
        """Delete a Kanban column."""
        return await self._delete(DELETE_COLUMN.format(projectId=projectId, columnId=columnId))

    # =========================================================================
    # Tags
    # =========================================================================

    async def get_tags(self) -> list[Tag]:
        """Return all user tags."""
        response = await self._get(TAGS)
        return [Tag.from_dict(tag) for tag in response]

    async def create_tag(
        self, name: str, label: str | None = None, color: str | None = None
    ) -> Tag:
        """Create a tag."""
        body: dict[str, Any] = {"name": name, "label": label or name}
        if color:
            body["color"] = color
        response = await self._post(TAGS, json.dumps(body))
        return Tag.from_dict(response)

    # =========================================================================
    # Habits
    # =========================================================================

    async def get_habits(self) -> list[dict[str, Any]]:
        """Return all habits."""
        return await self._get(HABITS)

    async def get_habit(self, habitId: str) -> dict[str, Any]:
        """Return single habit by ID."""
        return await self._get(HABIT.format(habitId=habitId))

    async def get_habit_sections(self) -> list[dict[str, Any]]:
        """Return habit sections."""
        return await self._get(HABIT_SECTIONS)

    async def create_habit(self, habit_data: dict[str, Any]) -> dict[str, Any]:
        """Create a habit."""
        return await self._post(HABITS, json.dumps(habit_data))

    async def update_habit(self, habitId: str, habit_data: dict[str, Any]) -> dict[str, Any]:
        """Update a habit."""
        return await self._post(HABIT.format(habitId=habitId), json.dumps(habit_data))

    async def checkin_habit(self, habitId: str, checkin_data: dict[str, Any]) -> dict[str, Any]:
        """Record or update a habit check-in."""
        return await self._post(HABIT_CHECKIN.format(habitId=habitId), json.dumps(checkin_data))

    async def get_habit_checkins(
        self, habitIds: list[str], from_date: str, to_date: str
    ) -> list[dict[str, Any]]:
        """Get habit check-ins history."""
        url = f"{HABIT_CHECKINS}?habitIds={','.join(habitIds)}&from={from_date}&to={to_date}"
        return await self._get(url)

    # =========================================================================
    # User Preferences
    # =========================================================================

    async def get_user_preferences(self) -> dict[str, Any]:
        """Return user preferences and settings."""
        return await self._get(PREFERENCES)

    # =========================================================================
    # HTTP Helpers
    # =========================================================================

    async def _get(self, url: str) -> Any:
        response = await self._session.get(f"https://{url}", headers=self._headers)
        return await self._get_response(response)

    async def _post(self, url: str, json_body: str | None = None) -> Any:
        headers = dict(self._headers)
        headers["Content-Type"] = "application/json"
        response = await self._session.post(
            f"https://{url}",
            headers=headers,
            data=json_body if json_body else None,
        )
        return await self._get_response(response)

    async def _delete(self, url: str) -> Any:
        response = await self._session.delete(f"https://{url}", headers=self._headers)
        return await self._get_response(response)

    async def _get_response(self, response: ClientResponse) -> Any:
        if response.ok:
            if response.status == 204:
                return {"status": "Success"}
            try:
                json_data = await response.json()
            except Exception:  # noqa: BLE001
                return {"status": "Success"}

            if json_data is None:
                return {"status": "Success"}
            return json_data

        try:
            err_content = await response.json()
        except Exception:
            err_content = await response.text()

        raise Exception(
            f"Unsuccessful response from TickTick, status code: {response.status}, content: {err_content}"
        )

