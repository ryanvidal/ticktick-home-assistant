"""Tests for TickTick TodoListEntity and task completion/reopening."""

import asyncio
from datetime import date, datetime
import unittest
from unittest.mock import AsyncMock, MagicMock

import tests  # Initializes mocks and sys.path

from custom_components.ticktick.ticktick_api_python.models.project import Project
from custom_components.ticktick.ticktick_api_python.models.project_with_tasks import (
    ProjectWithTasks,
)
from custom_components.ticktick.ticktick_api_python.models.task import (
    Task,
    TaskStatus,
)
from custom_components.ticktick.todo import (
    TickTickTodoListEntity,
    _format_date_for_comparison,
    _map_task,
)
from homeassistant.components.todo import TodoItem, TodoItemStatus


class TestTodoEntity(unittest.TestCase):
    """Test suite for TickTickTodoListEntity."""

    def setUp(self):
        """Set up mock coordinator and entity."""
        self.coordinator = MagicMock()
        self.coordinator.api = MagicMock()
        self.coordinator.api.complete_task = AsyncMock(return_value="Success")
        self.coordinator.api.update_task = AsyncMock(return_value=None)
        self.coordinator.api.create_task = AsyncMock(return_value=None)
        self.coordinator.api.delete_task = AsyncMock(return_value="Success")
        self.coordinator.async_refresh = AsyncMock(return_value=None)

        self.entity = TickTickTodoListEntity(
            coordinator=self.coordinator,
            config_entry_id="entry_1",
            project_id="proj_1",
            project_name="My Project",
        )

    def test_format_date_for_comparison(self):
        """Test date comparison formatting helper."""
        self.assertEqual(_format_date_for_comparison(None), "")
        self.assertEqual(_format_date_for_comparison("2026-03-15"), "2026-03-15")
        dt = datetime(2026, 3, 15, 12, 0)
        self.assertEqual(_format_date_for_comparison(dt), "2026-03-15 12:00:00")
        d = date(2026, 3, 15)
        self.assertEqual(_format_date_for_comparison(d), "2026-03-15")
        # All-day TickTick ISO string matches date
        self.assertEqual(
            _format_date_for_comparison(d),
            _format_date_for_comparison("2026-03-15T00:00:00+0000"),
        )

    def test_map_task_create_and_update(self):
        """Test converting TodoItem to Task."""
        todo_item = TodoItem(
            uid="t1",
            summary="Item Summary",
            description="Item Notes",
            due=date(2026, 3, 15),
        )

        # Mapping for creation with date-only sets isAllDay=True
        task, modified = _map_task(todo_item, "proj_1")
        self.assertEqual(task.projectId, "proj_1")
        self.assertEqual(task.title, "Item Summary")
        self.assertEqual(task.content, "Item Notes")
        self.assertEqual(task.dueDate, todo_item.due)
        self.assertTrue(task.isAllDay)

        # Mapping for update of existing task
        existing_task = Task(
            id="t1",
            projectId="proj_1",
            title="Old Summary",
            content="Old Notes",
            dueDate="2026-03-10T00:00:00+0000",
        )
        updated_task, is_modified = _map_task(todo_item, "proj_1", existing_task)
        self.assertTrue(is_modified)
        self.assertEqual(updated_task.title, "Item Summary")
        self.assertEqual(updated_task.content, "Item Notes")
        self.assertEqual(updated_task.dueDate, date(2026, 3, 15))
        self.assertTrue(updated_task.isAllDay)

    def test_handle_coordinator_update(self):
        """Test updating entity items from coordinator data."""
        pwt = ProjectWithTasks(
            project=Project(id="proj_1", name="My Project"),
            tasks=[
                Task(
                    id="t1",
                    projectId="proj_1",
                    title="Task 1",
                    status=TaskStatus.NORMAL,
                    dueDate="2026-09-10T00:00:00+0000",
                    isAllDay=True,
                ),
                Task(
                    id="t2",
                    projectId="proj_1",
                    title="Task 2",
                    status=TaskStatus.COMPLETED,
                    dueDate="2026-09-10T14:30:00+0000",
                    isAllDay=False,
                ),
            ],
        )
        self.coordinator.data = [pwt]

        self.entity._handle_coordinator_update()

        items = self.entity._attr_todo_items
        self.assertEqual(len(items), 2)
        # Note: tasks are prepended so t2 is first, t1 second
        t1_item = next(i for i in items if i.uid == "t1")
        t2_item = next(i for i in items if i.uid == "t2")
        self.assertEqual(t1_item.status, TodoItemStatus.NEEDS_ACTION)
        self.assertEqual(t2_item.status, TodoItemStatus.COMPLETED)
        # t1 was isAllDay, should be parsed to date
        self.assertIsInstance(t1_item.due, date)
        self.assertNotIsInstance(t1_item.due, datetime)
        self.assertEqual(t1_item.due, date(2026, 9, 10))
        # t2 was time-based, should be parsed to datetime
        self.assertIsInstance(t2_item.due, datetime)

    def test_async_create_todo_item(self):
        """Test async_create_todo_item call with date."""
        async def run():
            item = TodoItem(
                summary="New Todo with date",
                description="Notes",
                status=TodoItemStatus.NEEDS_ACTION,
                due=date(2026, 9, 10),
            )
            await self.entity.async_create_todo_item(item)
            self.coordinator.api.create_task.assert_called_once()
            called_task = self.coordinator.api.create_task.call_args[0][0]
            # Ensure JSON serialization doesn't throw TypeError for date
            json_str = called_task.toJSON()
            self.assertIn("2026-09-10T00:00:00", json_str)
            self.coordinator.async_refresh.assert_called_once()

        asyncio.run(run())

    def test_async_update_todo_item_complete(self):
        """Test completing an existing item."""
        async def run():
            # Setup existing item
            self.entity._attr_todo_items = [
                TodoItem(uid="t1", summary="Task 1", status=TodoItemStatus.NEEDS_ACTION)
            ]
            self.coordinator.data = [
                ProjectWithTasks(
                    project=Project(id="proj_1", name="My Project"),
                    tasks=[Task(id="t1", projectId="proj_1", title="Task 1", status=TaskStatus.NORMAL)],
                )
            ]

            update = TodoItem(uid="t1", summary="Task 1", status=TodoItemStatus.COMPLETED)
            await self.entity.async_update_todo_item(update)

            self.coordinator.api.complete_task.assert_called_once_with(
                projectId="proj_1", taskId="t1"
            )
            self.coordinator.async_refresh.assert_called_once()

        asyncio.run(run())

    def test_async_update_todo_item_uncomplete_reopen(self):
        """Test uncompleting / reopening a task sets status back to 0."""
        async def run():
            # Setup completed existing item
            self.entity._attr_todo_items = [
                TodoItem(uid="t1", summary="Task 1", status=TodoItemStatus.COMPLETED)
            ]
            api_task = Task(id="t1", projectId="proj_1", title="Task 1", status=TaskStatus.COMPLETED)
            self.coordinator.data = [
                ProjectWithTasks(
                    project=Project(id="proj_1", name="My Project"),
                    tasks=[api_task],
                )
            ]

            update = TodoItem(uid="t1", summary="Task 1", status=TodoItemStatus.NEEDS_ACTION)
            await self.entity.async_update_todo_item(update)

            self.coordinator.api.update_task.assert_called_once()
            call_arg = self.coordinator.api.update_task.call_args[0][0]
            # Should be updated with NORMAL status (0)
            self.assertEqual(call_arg.status, TaskStatus.NORMAL)
            self.coordinator.async_refresh.assert_called_once()

        asyncio.run(run())

    def test_async_delete_todo_items(self):
        """Test deleting items."""
        async def run():
            await self.entity.async_delete_todo_items(["t1", "t2"])
            self.assertEqual(self.coordinator.api.delete_task.call_count, 2)
            self.coordinator.async_refresh.assert_called_once()

        asyncio.run(run())


if __name__ == "__main__":
    unittest.main()
