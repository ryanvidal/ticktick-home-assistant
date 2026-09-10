import asyncio
from datetime import date, datetime, time
from typing import Any

from custom_components.ticktick.coordinator import TickTickCoordinator
from custom_components.ticktick.ticktick_api_python.models.task import Task, TaskStatus

from homeassistant.components.todo import (
    TodoItem,
    TodoItemStatus,
    TodoListEntity,
    TodoListEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Set up the TickTick todo platform config entry."""
    coordinator: TickTickCoordinator = hass.data[DOMAIN][entry.entry_id]
    projects = await coordinator.async_get_projects()
    async_add_entities(
        TickTickTodoListEntity(coordinator, entry.entry_id, project.id, project.name)
        for project in projects
    )


def _format_date_for_comparison(date_value: Any) -> str:
    """Format a date value for comparison, handling different types."""
    if date_value is None:
        return ""
    if isinstance(date_value, datetime):
        return date_value.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(date_value, date):
        return date_value.strftime("%Y-%m-%d")
    if isinstance(date_value, str):
        s = date_value.strip()
        if not s:
            return ""
        try:
            dt_obj = datetime.fromisoformat(s)
            if dt_obj.hour == 0 and dt_obj.minute == 0 and dt_obj.second == 0:
                return dt_obj.strftime("%Y-%m-%d")
            return dt_obj.strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            return s
    return str(date_value).strip()


def _map_task(
    item: TodoItem, projectId: str, api_task: Task | None = None
) -> tuple[Task, bool]:
    """Convert a TodoItem to Task."""
    modified = False
    if api_task:
        if (item.summary or "").strip() != (api_task.title or "").strip():
            api_task.title = item.summary
            modified = True
        if (item.description or "").strip() != (api_task.content or "").strip():
            api_task.content = item.description
            modified = True

        # Handle due date comparison with proper type checking
        item_due_str = _format_date_for_comparison(item.due)
        api_due_str = _format_date_for_comparison(api_task.dueDate)

        if item_due_str != api_due_str:
            api_task.dueDate = item.due
            if isinstance(item.due, datetime):
                api_task.isAllDay = False
            elif isinstance(item.due, date):
                api_task.isAllDay = True
            elif item.due is None:
                api_task.isAllDay = False
            modified = True

        return api_task, modified

    is_all_day = None
    if isinstance(item.due, datetime):
        is_all_day = False
    elif isinstance(item.due, date):
        is_all_day = True

    return Task(
        projectId=projectId,
        title=item.summary,
        content=item.description,
        dueDate=item.due,
        isAllDay=is_all_day,
    ), modified


class TickTickTodoListEntity(CoordinatorEntity[TickTickCoordinator], TodoListEntity):
    """A TickTick TodoListEntity."""

    _attr_supported_features = (
        TodoListEntityFeature.CREATE_TODO_ITEM
        | TodoListEntityFeature.UPDATE_TODO_ITEM
        | TodoListEntityFeature.DELETE_TODO_ITEM
        | TodoListEntityFeature.SET_DUE_DATE_ON_ITEM
        | TodoListEntityFeature.SET_DUE_DATETIME_ON_ITEM
        | TodoListEntityFeature.SET_DESCRIPTION_ON_ITEM
    )

    def __init__(
        self,
        coordinator: TickTickCoordinator,
        config_entry_id: str,
        project_id: str,
        project_name: str,
    ) -> None:
        """Initialize TickTickTodoListEntity."""
        super().__init__(coordinator=coordinator)
        self._project_id = project_id
        self._attr_unique_id = f"{config_entry_id}-{project_id}"
        self._attr_name = project_name
        self._attr_todo_items = []

    @callback
    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""

        projects_with_tasks = self.coordinator.data

        if projects_with_tasks is None:
            self._attr_todo_items = None
        else:
            tasks_to_add = []
            for project_with_tasks in projects_with_tasks:
                if (
                    project_with_tasks.project.id != self._project_id
                    or not project_with_tasks.tasks
                ):
                    continue

                for task in project_with_tasks.tasks:
                    due_val = None
                    if task.dueDate:
                        try:
                            dt_obj = datetime.fromisoformat(task.dueDate)
                            if task.isAllDay:
                                due_val = dt_obj.date()
                            else:
                                due_val = dt_util.as_local(dt_obj)
                        except (ValueError, TypeError):
                            due_val = task.dueDate

                    tasks_to_add.insert(0,  # noqa: PERF401
                        TodoItem(
                            uid=task.id,
                            summary=task.title,
                            status=TodoItemStatus.COMPLETED
                            if task.status == TaskStatus.COMPLETED
                            else TodoItemStatus.NEEDS_ACTION,
                            due=due_val,
                            description=task.content or None,  # Don't use empty string
                        )
                    )

            if tasks_to_add:
                self._attr_todo_items = tasks_to_add

        super()._handle_coordinator_update()

    async def async_create_todo_item(self, item: TodoItem) -> None:
        """Create a To-do item."""
        if item.status != TodoItemStatus.NEEDS_ACTION:
            raise ValueError("Only active tasks may be created.")
        mapped_task, _ = _map_task(item, self._project_id)
        await self.coordinator.api.create_task(mapped_task)
        await self.coordinator.async_refresh()

    async def async_update_todo_item(self, item: TodoItem) -> None:
        """Update a To-do item."""

        async def process_status_change() -> bool:
            if item.status is not None:
                # Only update status if changed
                for existing_item in self._attr_todo_items or ():
                    if existing_item.uid != item.uid:
                        continue

                    if item.status != existing_item.status:
                        if item.status == TodoItemStatus.COMPLETED:
                            await self.coordinator.api.complete_task(
                                projectId=self._project_id, taskId=item.uid
                            )
                            return True
                        if item.status == TodoItemStatus.NEEDS_ACTION:
                            if api_task:
                                api_task.status = TaskStatus.NORMAL
                                await self.coordinator.api.update_task(api_task)
                            else:
                                await self.coordinator.api.update_task(
                                    {
                                        "id": item.uid,
                                        "projectId": self._project_id,
                                        "title": item.summary or existing_item.summary,
                                        "status": 0,
                                    }
                                )
                            return True
            return False

        projects_with_tasks = self.coordinator.data
        api_task = next(
            (
                task
                for project_with_tasks in projects_with_tasks
                if project_with_tasks.tasks
                for task in project_with_tasks.tasks
                if task.id == item.uid
            ),
            None,
        )

        if await process_status_change():  # This should be changed if completing the task will support also changing description etc.
            await self.coordinator.async_refresh()
            return

        mapped_task, is_modified = _map_task(item, self._project_id, api_task)

        if is_modified:
            await self.coordinator.api.update_task(mapped_task)

        await self.coordinator.async_refresh()

    async def async_delete_todo_items(self, uids: list[str]) -> None:
        """Delete a To-do item."""
        await asyncio.gather(
            *[
                self.coordinator.api.delete_task(projectId=self._project_id, taskId=uid)
                for uid in uids
            ]
        )
        await self.coordinator.async_refresh()

    async def async_added_to_hass(self) -> None:
        """When entity is added to hass update state from existing coordinator data."""
        await super().async_added_to_hass()
        self._handle_coordinator_update()
