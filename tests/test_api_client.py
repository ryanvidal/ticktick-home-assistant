"""Tests for TickTickAPIClient covering all OpenAPI endpoints."""

import asyncio
import json
import unittest
from unittest.mock import MagicMock

import tests  # Initializes mocks and sys.path

from custom_components.ticktick.ticktick_api_python.models.project import Project
from custom_components.ticktick.ticktick_api_python.models.task import Task
from custom_components.ticktick.ticktick_api_python.ticktick_api import TickTickAPIClient


class TestTickTickAPIClient(unittest.TestCase):
    """Test suite for TickTickAPIClient."""

    def setUp(self):
        """Set up mock session and client."""
        self.session = MagicMock()
        self.response = MagicMock()
        self.response.ok = True
        self.response.status = 200

        self.last_url = None
        self.last_headers = None
        self.last_data = None

        async def mock_get(url, headers=None):
            self.last_url = url
            self.last_headers = headers
            return self.response

        async def mock_post(url, headers=None, data=None):
            self.last_url = url
            self.last_headers = headers
            self.last_data = data
            return self.response

        async def mock_delete(url, headers=None):
            self.last_url = url
            self.last_headers = headers
            return self.response

        self.session.get = mock_get
        self.session.post = mock_post
        self.session.delete = mock_delete

        self.client = TickTickAPIClient("test_token_xyz", self.session)

    def test_headers_and_initialization(self):
        """Verify client initializes with Authorization Bearer header."""
        self.assertIn("Authorization", self.client._headers)
        self.assertEqual(self.client._headers["Authorization"], "Bearer test_token_xyz")

    def test_get_task(self):
        """Test get_task endpoint."""
        async def run():
            async def json_func():
                return {"id": "t1", "projectId": "p1", "title": "Buy Apples", "status": 0}
            self.response.json = json_func

            task = await self.client.get_task("p1", "t1")
            self.assertEqual(task.title, "Buy Apples")
            self.assertIn("/project/p1/task/t1", self.last_url)

            raw = await self.client.get_task("p1", "t1", returnAsJson=True)
            self.assertEqual(raw["id"], "t1")

        asyncio.run(run())

    def test_create_and_update_task(self):
        """Test create_task and update_task endpoints."""
        async def run():
            async def json_func():
                return {"id": "t1", "projectId": "p1", "title": "New Task", "status": 0}
            self.response.json = json_func

            task = Task(projectId="p1", title="New Task")
            created = await self.client.create_task(task)
            self.assertEqual(created.id, "t1")
            self.assertIn("/open/v1/task", self.last_url)

            # Update
            task.id = "t1"
            updated = await self.client.update_task(task)
            self.assertEqual(updated.id, "t1")
            self.assertIn("/open/v1/task/t1", self.last_url)

        asyncio.run(run())

    def test_complete_and_delete_task(self):
        """Test complete_task and delete_task endpoints."""
        async def run():
            async def json_func():
                return {"status": "Success"}
            self.response.json = json_func

            res_comp = await self.client.complete_task("p1", "t1")
            self.assertIn("/project/p1/task/t1/complete", self.last_url)
            self.assertEqual(res_comp["status"], "Success")

            res_del = await self.client.delete_task("p1", "t1")
            self.assertIn("/project/p1/task/t1", self.last_url)
            self.assertEqual(res_del["status"], "Success")

        asyncio.run(run())

    def test_complete_multiple_tasks(self):
        """Test complete_multiple_tasks batch endpoint."""
        async def run():
            async def json_func():
                return ["t1", "t2", "t3"]
            self.response.json = json_func

            res = await self.client.complete_multiple_tasks(["t1", "t2", "t3"], projectId="p1")
            self.assertEqual(res, ["t1", "t2", "t3"])
            self.assertIn("/open/v1/task/completeTasks", self.last_url)
            payload = json.loads(self.last_data)
            self.assertEqual(payload["taskIds"], ["t1", "t2", "t3"])
            self.assertEqual(payload["projectId"], "p1")

        asyncio.run(run())

    def test_move_tasks(self):
        """Test move_tasks endpoint."""
        async def run():
            async def json_func():
                return [{"id": "t1", "etag": "abc"}]
            self.response.json = json_func

            moves = [{"taskId": "t1", "fromProjectId": "p1", "toProjectId": "p2"}]
            res = await self.client.move_tasks(moves)
            self.assertIn("/open/v1/task/move", self.last_url)
            self.assertEqual(res[0]["id"], "t1")

        asyncio.run(run())

    def test_batch_tasks(self):
        """Test batch_tasks endpoint."""
        async def run():
            async def json_func():
                return {"id2etag": {"t1": "tag1"}, "id2error": {}}
            self.response.json = json_func

            res = await self.client.batch_tasks(
                add_tasks=[{"title": "Task 1", "projectId": "p1"}],
                update_tasks=[{"id": "t1", "title": "Updated", "projectId": "p1"}],
            )
            self.assertIn("/open/v1/task/batch", self.last_url)
            self.assertIn("t1", res["id2etag"])

        asyncio.run(run())

    def test_get_completed_tasks(self):
        """Test get_completed_tasks endpoint."""
        async def run():
            async def json_func():
                return [{"id": "t1", "title": "Done Task", "status": 2}]
            self.response.json = json_func

            res = await self.client.get_completed_tasks(
                projectIds=["p1"], startDate="2026-03-01T00:00:00+0000"
            )
            self.assertIn("/open/v1/task/completed", self.last_url)
            self.assertEqual(len(res), 1)

        asyncio.run(run())

    def test_filter_and_undone_tasks(self):
        """Test filter_tasks and get_undone_tasks endpoints."""
        async def run():
            async def json_func():
                return [{"id": "t1", "title": "Filter Task"}]
            self.response.json = json_func

            filtered = await self.client.filter_tasks(
                projectIds=["p1"], priority=[5], tag=["urgent"]
            )
            self.assertIn("/open/v1/task/filter", self.last_url)
            self.assertEqual(len(filtered), 1)

            undone = await self.client.get_undone_tasks(
                startDate="2026-03-01T00:00:00+0000", endDate="2026-03-14T00:00:00+0000"
            )
            self.assertIn("/open/v1/task/undone", self.last_url)
            self.assertEqual(len(undone), 1)

        asyncio.run(run())

    def test_search_tasks(self):
        """Test search_tasks endpoint."""
        async def run():
            async def json_func():
                return [{"id": "t1", "title": "Found"}]
            self.response.json = json_func

            res = await self.client.search_tasks(keywords="meeting", projectIds=["p1"], tags=["work"])
            self.assertIn("/open/v1/task/search", self.last_url)
            payload = json.loads(self.last_data)
            self.assertEqual(payload["keywords"], "meeting")
            self.assertEqual(payload["tags"], ["work"])

        asyncio.run(run())

    def test_task_comments(self):
        """Test task comments endpoints."""
        async def run():
            async def json_func():
                return [{"id": "c1", "content": "Hello"}]
            self.response.json = json_func

            comments = await self.client.get_task_comments("p1", "t1")
            self.assertIn("/project/p1/task/t1/comments", self.last_url)
            self.assertEqual(comments[0]["content"], "Hello")

            await self.client.add_task_comment("p1", "t1", "New Comment")
            self.assertIn("/project/p1/task/t1/comment", self.last_url)

            await self.client.delete_task_comment("p1", "t1", "c1")
            self.assertIn("/project/p1/task/t1/comment/c1", self.last_url)

        asyncio.run(run())

    def test_project_operations(self):
        """Test project CRUD and members endpoints."""
        async def run():
            async def json_func():
                return [
                    {"id": "p1", "name": "Tasks", "kind": "TASK", "closed": False, "sortOrder": 0},
                    {"id": "p2", "name": "Notes", "kind": "NOTE", "closed": False, "sortOrder": 1},
                ]
            self.response.json = json_func

            projects = await self.client.get_projects()
            # Verify NOTE project is filtered out by default
            self.assertEqual(len(projects), 1)
            self.assertEqual(projects[0].id, "p1")

            # get_project
            async def json_single():
                return {"id": "p1", "name": "Tasks", "kind": "TASK", "sortOrder": 0}
            self.response.json = json_single
            proj = await self.client.get_project("p1")
            self.assertEqual(proj.name, "Tasks")
            self.assertIn("/project/p1", self.last_url)

            # create_project
            new_p = Project(name="Created")
            await self.client.create_project(new_p)
            self.assertIn("/open/v1/project", self.last_url)

            # update_project
            await self.client.update_project("p1", new_p)
            self.assertIn("/project/p1", self.last_url)

            # delete_project
            await self.client.delete_project("p1")
            self.assertIn("/project/p1", self.last_url)

            # get_project_members
            async def json_members():
                return [{"userId": 1, "name": "Alice"}]
            self.response.json = json_members
            members = await self.client.get_project_members("p1")
            self.assertEqual(members[0]["name"], "Alice")

        asyncio.run(run())

    def test_columns_and_tags(self):
        """Test columns and tags endpoints."""
        async def run():
            async def json_columns():
                return [{"id": "col1", "projectId": "p1", "name": "Column 1", "sortOrder": 0}]
            self.response.json = json_columns

            cols = await self.client.get_columns("p1")
            self.assertEqual(len(cols), 1)
            self.assertEqual(cols[0].name, "Column 1")

            async def json_single_column():
                return {"id": "col1", "projectId": "p1", "name": "Column 1", "sortOrder": 0}
            self.response.json = json_single_column

            await self.client.create_column("p1", "New Col")
            self.assertIn("/project/p1/column", self.last_url)

            await self.client.update_column("p1", "col1", "Updated Col")
            self.assertIn("/project/p1/column/col1", self.last_url)

            await self.client.delete_column("p1", "col1")
            self.assertIn("/project/p1/column/col1", self.last_url)

            # Tags
            async def json_tags():
                return [{"name": "home", "label": "Home", "color": "#123456", "type": 1}]
            self.response.json = json_tags

            tags = await self.client.get_tags()
            self.assertEqual(len(tags), 1)
            self.assertEqual(tags[0].name, "home")

            async def json_single_tag():
                return {"name": "work", "label": "Work", "color": "#ABCDEF", "type": 1}
            self.response.json = json_single_tag

            await self.client.create_tag("work", label="Work", color="#ABCDEF")
            self.assertIn("/open/v1/tag", self.last_url)

        asyncio.run(run())

    def test_habits_and_preferences(self):
        """Test habits and user preferences endpoints."""
        async def run():
            async def json_habits():
                return [{"id": "h1", "name": "Read", "goal": 1.0}]
            self.response.json = json_habits

            habits = await self.client.get_habits()
            self.assertEqual(habits[0]["name"], "Read")

            await self.client.get_habit("h1")
            self.assertIn("/open/v1/habit/h1", self.last_url)

            await self.client.get_habit_sections()
            self.assertIn("/open/v1/habit/sections", self.last_url)

            await self.client.create_habit({"name": "Gym"})
            self.assertIn("/open/v1/habit", self.last_url)

            await self.client.update_habit("h1", {"name": "Read 20 pages"})
            self.assertIn("/open/v1/habit/h1", self.last_url)

            await self.client.checkin_habit("h1", {"status": 0, "value": 1.0})
            self.assertIn("/open/v1/habit/h1/checkin", self.last_url)

            await self.client.get_habit_checkins(["h1"], "20260301", "20260307")
            self.assertIn("/open/v1/habit/checkins?habitIds=h1&from=20260301&to=20260307", self.last_url)

            # Preferences
            async def json_pref():
                return {"timeZone": "UTC"}
            self.response.json = json_pref
            prefs = await self.client.get_user_preferences()
            self.assertEqual(prefs["timeZone"], "UTC")

        asyncio.run(run())

    def test_http_status_handling(self):
        """Test 204 No Content, null JSON, and error responses."""
        async def run():
            # 204 No Content
            self.response.status = 204
            self.response.ok = True
            res_204 = await self.client.delete_project("p1")
            self.assertEqual(res_204["status"], "Success")

            # Null JSON
            self.response.status = 200
            async def null_json():
                return None
            self.response.json = null_json
            res_null = await self.client.get_project_groups()
            self.assertEqual(res_null["status"], "Success")

            # Error response 401
            self.response.ok = False
            self.response.status = 401
            async def err_json():
                return {"error": "Invalid Token"}
            self.response.json = err_json
            with self.assertRaises(Exception) as ctx:
                await self.client.get_projects()
            self.assertIn("401", str(ctx.exception))

        asyncio.run(run())


if __name__ == "__main__":
    unittest.main()
