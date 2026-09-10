"""Tests for all TickTick Python API data models."""

from datetime import datetime
import json
import unittest

import tests  # Initializes mocks and sys.path

from custom_components.ticktick.ticktick_api_python.models.check_list_item import (
    CheckListItem,
    TaskStatus,
)
from custom_components.ticktick.ticktick_api_python.models.column import Column
from custom_components.ticktick.ticktick_api_python.models.comment import TaskComment
from custom_components.ticktick.ticktick_api_python.models.habit import (
    Habit,
    HabitCheckin,
    HabitSection,
)
from custom_components.ticktick.ticktick_api_python.models.project import (
    Kind,
    Permission,
    Project,
    ViewMode,
)
from custom_components.ticktick.ticktick_api_python.models.project_group import ProjectGroup
from custom_components.ticktick.ticktick_api_python.models.project_with_tasks import (
    ProjectWithTasks,
)
from custom_components.ticktick.ticktick_api_python.models.tag import Tag
from custom_components.ticktick.ticktick_api_python.models.task import (
    Task,
    TaskPriority,
)


class TestTaskModel(unittest.TestCase):
    """Tests for Task and CheckListItem models."""

    def test_task_from_dict_and_to_json(self):
        """Test full task parsing from dictionary and JSON serialization."""
        data = {
            "id": "task_1",
            "projectId": "proj_1",
            "title": "Complete integration tests",
            "content": "Add unit tests for all models and services",
            "desc": "Checklist notes",
            "priority": 5,
            "sortOrder": 100,
            "isAllDay": False,
            "startDate": "2026-03-15T09:00:00+0000",
            "dueDate": "2026-03-15T17:00:00+0000",
            "completedTime": None,
            "timeZone": "America/New_York",
            "reminders": ["TRIGGER:P0DT9H0M0S"],
            "repeatFlag": "RRULE:FREQ=DAILY;INTERVAL=1",
            "repeatFrom": "2",
            "status": 0,
            "tags": ["tests", "home-assistant"],
            "parentId": "parent_99",
            "kind": "TEXT",
            "assigneeUsername": "alice",
            "focusSummaries": [{"pomoCount": 2}],
            "items": [
                {
                    "id": "sub_1",
                    "title": "Subtask item",
                    "status": 0,
                    "sortOrder": 1,
                }
            ],
        }

        task = Task.from_dict(data)
        self.assertEqual(task.id, "task_1")
        self.assertEqual(task.projectId, "proj_1")
        self.assertEqual(task.title, "Complete integration tests")
        self.assertEqual(task.content, "Add unit tests for all models and services")
        self.assertEqual(task.priority, TaskPriority.HIGH)
        self.assertEqual(task.status, TaskStatus.NORMAL)
        self.assertEqual(task.tags, ["tests", "home-assistant"])
        self.assertEqual(task.repeatFrom, "2")
        self.assertEqual(task.parentId, "parent_99")
        self.assertEqual(task.kind, "TEXT")
        self.assertEqual(task.assigneeUsername, "alice")
        self.assertEqual(len(task.items), 1)
        self.assertEqual(task.items[0].title, "Subtask item")

        # Verify to_dict and toJSON
        task_dict = task.to_dict()
        self.assertEqual(task_dict["id"], "task_1")
        self.assertEqual(task_dict["status"], 0)
        self.assertEqual(task_dict["priority"], 5)
        self.assertEqual(task_dict["tags"], ["tests", "home-assistant"])
        self.assertEqual(task_dict["repeatFrom"], "2")
        self.assertEqual(task_dict["items"][0]["status"], 0)

        json_str = task.toJSON()
        parsed = json.loads(json_str)
        self.assertEqual(parsed["id"], "task_1")
        self.assertEqual(parsed["tags"], ["tests", "home-assistant"])

    def test_task_status_transitions(self):
        """Test task status handling across normal, completed, and abandoned states."""
        # Normal (0)
        task_normal = Task(projectId="p", title="T", status=TaskStatus.NORMAL)
        self.assertEqual(task_normal.to_dict()["status"], 0)

        # Completed (2)
        task_completed = Task(projectId="p", title="T", status=TaskStatus.COMPLETED)
        self.assertEqual(task_completed.to_dict()["status"], 2)

        # Abandoned (-1)
        task_abandoned = Task(projectId="p", title="T", status=TaskStatus.ABANDONED)
        self.assertEqual(task_abandoned.to_dict()["status"], -1)

    def test_task_date_serialization(self):
        """Test date and datetime serialization in Task.to_dict and toJSON."""
        from datetime import date

        # Pure date object (e.g. from Home Assistant TodoItem due_date)
        task_date = Task(projectId="p", title="T", dueDate=date(2026, 9, 10))
        d_date = task_date.to_dict()
        self.assertTrue(d_date.get("isAllDay"))
        self.assertTrue(d_date["dueDate"].startswith("2026-09-10T00:00:00"))
        # Verify JSON serialization does not raise TypeError: Object of type date is not JSON serializable
        json_date = task_date.toJSON()
        self.assertIn("2026-09-10T00:00:00", json_date)

        # Datetime object (naive)
        task_dt = Task(projectId="p", title="T", dueDate=datetime(2026, 9, 10, 14, 30))
        d_dt = task_dt.to_dict()
        self.assertTrue(d_dt["dueDate"].startswith("2026-09-10T14:30:00"))
        json_dt = task_dt.toJSON()
        self.assertIn("2026-09-10T14:30:00", json_dt)

        # ISO string with colon in timezone
        task_str = Task(projectId="p", title="T", dueDate="2026-09-10T14:30:00+00:00")
        d_str = task_str.to_dict()
        self.assertEqual(d_str["dueDate"], "2026-09-10T14:30:00+0000")

    def test_task_from_dict_defaults(self):
        """Test default values when optional fields are omitted."""
        task = Task.from_dict({"projectId": "p123"})
        self.assertEqual(task.projectId, "p123")
        self.assertEqual(task.title, "Unnamed Task")
        self.assertEqual(task.priority, TaskPriority.NONE)
        self.assertEqual(task.status, TaskStatus.NORMAL)
        self.assertEqual(task.items, [])
        self.assertEqual(task.tags, [])
        self.assertEqual(task.reminders, [])

    def test_task_get_arg_names(self):
        """Test dynamic argument names inspection."""
        arg_names = Task.get_arg_names()
        self.assertIn("projectId", arg_names)
        self.assertIn("title", arg_names)
        self.assertIn("tags", arg_names)
        self.assertIn("repeatFrom", arg_names)
        self.assertIn("parentId", arg_names)
        self.assertNotIn("self", arg_names)
        self.assertNotIn("id", arg_names)

    def test_checklist_item(self):
        """Test CheckListItem serialization."""
        item = CheckListItem(
            id="sub_1",
            title="Sub Item",
            sortOrder=5,
            isAllDay=True,
            status=TaskStatus.NORMAL,
        )
        d = item.to_dict()
        self.assertEqual(d["id"], "sub_1")
        self.assertEqual(d["title"], "Sub Item")
        self.assertEqual(d["status"], 0)


class TestProjectModel(unittest.TestCase):
    """Tests for Project and ProjectGroup models."""

    def test_project_lifecycle_serialization(self):
        """Test Project serialization for create, update, and read."""
        proj = Project(
            name="New Project",
            color="#F18181",
            sortOrder=10,
            viewMode=ViewMode.KANBAN,
            kind=Kind.TASK,
        )
        d = proj.to_dict()
        self.assertEqual(d["name"], "New Project")
        self.assertEqual(d["color"], "#F18181")
        self.assertEqual(d["viewMode"], "kanban")
        self.assertEqual(d["kind"], "TASK")
        self.assertNotIn("id", d)

        # from_dict with existing project
        proj_from_dict = Project.from_dict(
            {
                "id": "proj_123",
                "name": "Existing",
                "viewMode": "timeline",
                "permission": "write",
                "kind": "TASK",
            }
        )
        self.assertEqual(proj_from_dict.id, "proj_123")
        self.assertEqual(proj_from_dict.viewMode, ViewMode.TIMELINE)
        self.assertEqual(proj_from_dict.permission, Permission.WRITE)

    def test_project_group(self):
        """Test ProjectGroup serialization."""
        group = ProjectGroup.from_dict({"id": "g1", "name": "Work", "sortOrder": 1, "showAll": False})
        self.assertEqual(group.id, "g1")
        self.assertEqual(group.name, "Work")
        self.assertEqual(group.to_dict()["showAll"], False)


class TestColumnsTagsHabitsModels(unittest.TestCase):
    """Tests for Column, Tag, Habit, and Comment models."""

    def test_column_model(self):
        """Test Column model serialization."""
        col = Column.from_dict({"id": "col_1", "projectId": "p1", "name": "Doing", "sortOrder": 2})
        self.assertEqual(col.id, "col_1")
        self.assertEqual(col.name, "Doing")
        self.assertEqual(col.to_dict()["sortOrder"], 2)

    def test_tag_model(self):
        """Test Tag model serialization."""
        tag = Tag.from_dict({"name": "urgent", "label": "Urgent", "color": "#FF0000", "type": 1})
        self.assertEqual(tag.name, "urgent")
        self.assertEqual(tag.label, "Urgent")
        self.assertEqual(tag.to_dict()["color"], "#FF0000")

    def test_habit_models(self):
        """Test Habit, HabitSection, and HabitCheckin models."""
        habit = Habit.from_dict(
            {
                "id": "h1",
                "name": "Drink Water",
                "goal": 8.0,
                "step": 1.0,
                "unit": "cups",
                "repeatRule": "RRULE:FREQ=DAILY;INTERVAL=1",
            }
        )
        self.assertEqual(habit.name, "Drink Water")
        self.assertEqual(habit.goal, 8.0)
        self.assertEqual(habit.to_dict()["unit"], "cups")

        section = HabitSection.from_dict({"id": "sec1", "name": "Health", "sortOrder": 0})
        self.assertEqual(section.name, "Health")

        checkin = HabitCheckin.from_dict(
            {"habitId": "h1", "status": 0, "goal": 8.0, "value": 8.0, "checkinStamp": 20260315}
        )
        self.assertEqual(checkin.habitId, "h1")
        self.assertEqual(checkin.to_dict()["checkinStamp"], 20260315)

    def test_comment_model(self):
        """Test TaskComment model."""
        comment = TaskComment.from_dict(
            {"id": "c1", "content": "Review needed", "creatorName": "Bob"}
        )
        self.assertEqual(comment.content, "Review needed")
        self.assertEqual(comment.to_dict()["creatorName"], "Bob")

    def test_project_with_tasks_and_columns(self):
        """Test ProjectWithTasks parses tasks and columns."""
        data = {
            "project": {"id": "p1", "name": "Project 1", "sortOrder": 0},
            "tasks": [
                {"id": "t1", "projectId": "p1", "title": "Active Task", "status": 0},
            ],
            "columns": [
                {"id": "c1", "projectId": "p1", "name": "Backlog", "sortOrder": 0},
                {"id": "c2", "projectId": "p1", "name": "Done", "sortOrder": 1},
            ],
        }
        pwt = ProjectWithTasks.from_dict(data)
        self.assertEqual(pwt.project.name, "Project 1")
        self.assertEqual(len(pwt.tasks), 1)
        self.assertEqual(len(pwt.columns), 2)
        self.assertEqual(pwt.columns[1].name, "Done")


if __name__ == "__main__":
    unittest.main()
