"""Tests for service handlers and date sanitization."""

import asyncio
from datetime import datetime
import unittest
from unittest.mock import AsyncMock, MagicMock

import tests  # Initializes mocks and sys.path

from custom_components.ticktick.service_handlers import (
    _sanitize_date,
    handle_batch_tasks,
    handle_checkin_habit,
    handle_complete_multiple_tasks,
    handle_complete_task,
    handle_create_project,
    handle_create_tag,
    handle_create_task,
    handle_delete_project,
    handle_delete_task,
    handle_get_detailed_project,
    handle_get_habits,
    handle_get_project,
    handle_get_projects,
    handle_get_tags,
    handle_get_task,
    handle_move_task,
    handle_search_tasks,
    handle_update_project,
    handle_update_task,
)
from custom_components.ticktick.ticktick_api_python.models.column import Column
from custom_components.ticktick.ticktick_api_python.models.project import Project
from custom_components.ticktick.ticktick_api_python.models.project_with_tasks import (
    ProjectWithTasks,
)
from custom_components.ticktick.ticktick_api_python.models.tag import Tag
from custom_components.ticktick.ticktick_api_python.models.task import (
    Task,
    TaskPriority,
    TaskStatus,
)


class MockServiceCall:
    """Mock Home Assistant ServiceCall object."""

    def __init__(self, data: dict):
        self.data = data


class TestServiceHandlers(unittest.TestCase):
    """Test suite for service handler functions."""

    def setUp(self):
        """Set up mock client."""
        self.client = MagicMock()

    def test_sanitize_date(self):
        """Test _sanitize_date across various inputs."""
        # None
        self.assertEqual(_sanitize_date(None, None), "")

        # Datetime object
        dt = datetime(2026, 3, 15, 12, 0, 0)
        res_dt = _sanitize_date(dt, "UTC")
        self.assertIn("2026-03-15T12:00:00+0000", res_dt)

        # Standard space separated string
        res_space = _sanitize_date("2026-03-15 12:00:00", "UTC")
        self.assertIn("2026-03-15T12:00:00+0000", res_space)

        # ISO string with T
        res_iso = _sanitize_date("2026-03-15T12:00:00", "UTC")
        self.assertIn("2026-03-15T12:00:00+0000", res_iso)

        # Date only
        res_date = _sanitize_date("2026-03-15", "UTC")
        self.assertIn("2026-03-15T00:00:00+0000", res_date)

        # Empty string
        self.assertEqual(_sanitize_date("", "UTC"), "")

        # Invalid date string logs error and raises ValueError
        with self.assertLogs("custom_components.ticktick.service_handlers", level="ERROR") as cm:
            with self.assertRaises(ValueError) as ctx:
                _sanitize_date("not-a-valid-date", "UTC")
            self.assertIn("Invalid date format", str(ctx.exception))
            self.assertTrue(any("Failed to parse date string" in log for log in cm.output))

    def test_handle_get_task(self):
        """Test handle_get_task service."""
        async def run():
            self.client.get_task = AsyncMock(return_value={"id": "t1", "title": "Buy Milk"})
            handler = await handle_get_task(self.client)
            call = MockServiceCall({"projectId": "p1", "taskId": "t1"})
            res = await handler(call)
            self.assertEqual(res["data"]["title"], "Buy Milk")
            self.client.get_task.assert_called_once_with(projectId="p1", taskId="t1", returnAsJson=True)

        asyncio.run(run())

    def test_handle_create_task(self):
        """Test handle_create_task service."""
        async def run():
            self.client.create_task = AsyncMock(return_value={"id": "t1", "title": "Created"})
            handler = await handle_create_task(self.client)
            call = MockServiceCall(
                {
                    "projectId": "p1",
                    "title": "Created",
                    "priority": "HIGH",
                    "tags": "work,urgent",
                    "dueDate": "2026-03-15 12:00:00",
                    "timeZone": "UTC",
                }
            )
            res = await handler(call)
            self.assertEqual(res["data"]["id"], "t1")
            self.client.create_task.assert_called_once()
            created_task = self.client.create_task.call_args[0][0]
            self.assertEqual(created_task.title, "Created")
            self.assertEqual(created_task.priority, TaskPriority.HIGH)
            self.assertEqual(created_task.tags, ["work", "urgent"])

        asyncio.run(run())

    def test_handle_update_task(self):
        """Test handle_update_task service with field updates and reopening."""
        async def run():
            self.client.get_task = AsyncMock(
                return_value={
                    "id": "t1",
                    "projectId": "p1",
                    "title": "Old Title",
                    "content": "Old Content",
                    "status": 2,
                    "tags": ["old"],
                }
            )
            self.client.update_task = AsyncMock(return_value={"id": "t1", "title": "New Title"})

            handler = await handle_update_task(self.client)
            call = MockServiceCall(
                {
                    "projectId": "p1",
                    "taskId": "t1",
                    "title": "New Title",
                    "status": "0",  # Uncomplete / reopen task
                    "tags": ["work", "urgent"],
                    "priority": "LOW",
                    "repeatFrom": "2",
                }
            )
            res = await handler(call)
            self.assertEqual(res["data"]["title"], "New Title")
            self.client.update_task.assert_called_once()
            updated_task = self.client.update_task.call_args[0][0]
            self.assertEqual(updated_task.title, "New Title")
            self.assertEqual(updated_task.status, TaskStatus.NORMAL)
            self.assertEqual(updated_task.tags, ["work", "urgent"])
            self.assertEqual(updated_task.priority, TaskPriority.LOW)
            self.assertEqual(updated_task.repeatFrom, "2")

        asyncio.run(run())

    def test_handle_complete_and_delete_task(self):
        """Test handle_complete_task, complete_multiple_tasks, and delete_task."""
        async def run():
            self.client.complete_task = AsyncMock(return_value="Success")
            comp_handler = await handle_complete_task(self.client)
            res1 = await comp_handler(MockServiceCall({"projectId": "p1", "taskId": "t1"}))
            self.assertEqual(res1["data"], "Success")

            self.client.complete_multiple_tasks = AsyncMock(return_value=["t1", "t2"])
            comp_mult_handler = await handle_complete_multiple_tasks(self.client)
            res2 = await comp_mult_handler(MockServiceCall({"taskIds": ["t1", "t2"], "projectId": "p1"}))
            self.assertEqual(res2["data"], ["t1", "t2"])

            self.client.delete_task = AsyncMock(return_value="Success")
            del_handler = await handle_delete_task(self.client)
            res3 = await del_handler(MockServiceCall({"projectId": "p1", "taskId": "t1"}))
            self.assertEqual(res3["data"], "Success")

        asyncio.run(run())

    def test_handle_move_task(self):
        """Test handle_move_task service."""
        async def run():
            self.client.move_tasks = AsyncMock(return_value=[{"id": "t1", "etag": "abc"}])
            handler = await handle_move_task(self.client)
            call = MockServiceCall({"taskId": "t1", "fromProjectId": "p1", "toProjectId": "p2"})
            res = await handler(call)
            self.assertEqual(res["data"][0]["id"], "t1")
            self.client.move_tasks.assert_called_once_with(
                [{"taskId": "t1", "fromProjectId": "p1", "toProjectId": "p2"}]
            )

        asyncio.run(run())

    def test_handle_search_tasks(self):
        """Test handle_search_tasks service."""
        async def run():
            self.client.search_tasks = AsyncMock(return_value=[{"id": "t1", "title": "Buy Apples"}])
            handler = await handle_search_tasks(self.client)
            call = MockServiceCall(
                {
                    "keywords": "Apples",
                    "projectIds": "p1,p2",
                    "tags": "groceries",
                    "status": 0,
                }
            )
            res = await handler(call)
            self.assertEqual(len(res["data"]), 1)
            self.client.search_tasks.assert_called_once_with(
                keywords="Apples",
                projectIds=["p1", "p2"],
                tags=["groceries"],
                status=[0],
                dueFrom=None,
                dueTo=None,
            )

            # Test invalid date handled cleanly
            with self.assertLogs("custom_components.ticktick.service_handlers", level="ERROR"):
                bad_call = MockServiceCall({"keywords": "Apples", "dueFrom": "bad-date-format"})
                bad_res = await handler(bad_call)
                self.assertIn("error", bad_res)
                self.assertIn("Invalid date format", bad_res["error"])

        asyncio.run(run())

    def test_handle_batch_tasks(self):
        """Test handle_batch_tasks service."""
        async def run():
            self.client.batch_tasks = AsyncMock(return_value={"id2etag": {"t1": "tag"}})
            handler = await handle_batch_tasks(self.client)
            call = MockServiceCall({"add": [{"title": "Task 1", "projectId": "p1"}]})
            res = await handler(call)
            self.assertIn("id2etag", res["data"])

        asyncio.run(run())

    def test_project_handlers(self):
        """Test project lifecycle handlers."""
        async def run():
            # get_projects
            self.client.get_projects = AsyncMock(return_value=[{"id": "p1", "name": "Work"}])
            handler_get_all = await handle_get_projects(self.client)
            res1 = await handler_get_all(MockServiceCall({}))
            self.assertEqual(res1["data"][0]["name"], "Work")

            # get_project
            self.client.get_project = AsyncMock(return_value={"id": "p1", "name": "Work"})
            handler_get = await handle_get_project(self.client)
            res2 = await handler_get(MockServiceCall({"projectId": "p1"}))
            self.assertEqual(res2["data"]["name"], "Work")

            # get_detailed_project
            pwt = ProjectWithTasks(
                project=Project(id="p1", name="Work"),
                tasks=[Task(id="t1", projectId="p1", title="Task 1")],
                columns=[Column(id="c1", projectId="p1", name="Column 1")],
            )
            self.client.get_project_with_tasks = AsyncMock(return_value=pwt)
            handler_detailed = await handle_get_detailed_project(self.client)
            res3 = await handler_detailed(MockServiceCall({"projectId": "p1"}))
            self.assertEqual(res3["project"]["name"], "Work")
            self.assertEqual(len(res3["tasks"]), 1)
            self.assertEqual(len(res3["columns"]), 1)

            # create_project
            self.client.create_project = AsyncMock(return_value={"id": "p2", "name": "Created"})
            handler_create = await handle_create_project(self.client)
            res4 = await handler_create(MockServiceCall({"name": "Created", "color": "#F18181"}))
            self.assertEqual(res4["data"]["id"], "p2")

            # update_project
            self.client.update_project = AsyncMock(return_value={"id": "p2", "name": "Updated"})
            handler_update = await handle_update_project(self.client)
            res5 = await handler_update(MockServiceCall({"projectId": "p2", "name": "Updated"}))
            self.assertEqual(res5["data"]["name"], "Updated")

            # delete_project
            self.client.delete_project = AsyncMock(return_value="Success")
            handler_delete = await handle_delete_project(self.client)
            res6 = await handler_delete(MockServiceCall({"projectId": "p2"}))
            self.assertEqual(res6["data"], "Success")

        asyncio.run(run())

    def test_tags_and_habits_handlers(self):
        """Test tag and habit handlers."""
        async def run():
            # get_tags
            self.client.get_tags = AsyncMock(return_value=[Tag(name="home", label="Home")])
            handler_get_tags = await handle_get_tags(self.client)
            res1 = await handler_get_tags(MockServiceCall({}))
            self.assertEqual(res1["tags"][0]["name"], "home")

            # create_tag
            self.client.create_tag = AsyncMock(return_value=Tag(name="work", label="Work"))
            handler_create_tag = await handle_create_tag(self.client)
            res2 = await handler_create_tag(MockServiceCall({"name": "work", "label": "Work"}))
            self.assertEqual(res2["data"]["name"], "work")

            # get_habits
            self.client.get_habits = AsyncMock(return_value=[{"id": "h1", "name": "Read"}])
            handler_get_habits = await handle_get_habits(self.client)
            res3 = await handler_get_habits(MockServiceCall({}))
            self.assertEqual(res3["habits"][0]["name"], "Read")

            # checkin_habit
            self.client.checkin_habit = AsyncMock(return_value={"status": "Success"})
            handler_checkin = await handle_checkin_habit(self.client)
            res4 = await handler_checkin(MockServiceCall({"habitId": "h1", "value": 1.0, "status": 0}))
            self.assertEqual(res4["data"]["status"], "Success")

        asyncio.run(run())


if __name__ == "__main__":
    unittest.main()
