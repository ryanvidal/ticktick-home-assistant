"""Tests for TickTickCoordinator."""

import asyncio
from datetime import timedelta
import logging
import unittest
from unittest.mock import AsyncMock, MagicMock

import tests  # Initializes mocks and sys.path

from custom_components.ticktick.coordinator import TickTickCoordinator
from custom_components.ticktick.ticktick_api_python.models.project import Project
from custom_components.ticktick.ticktick_api_python.models.project_with_tasks import (
    ProjectWithTasks,
)


class TestTickTickCoordinator(unittest.TestCase):
    """Test suite for TickTickCoordinator."""

    def setUp(self):
        """Set up test coordinator."""
        self.hass = MagicMock()
        self.logger = logging.getLogger("test_coordinator")
        self.entry = MagicMock()
        self.api = MagicMock()

        self.coordinator = TickTickCoordinator(
            hass=self.hass,
            logger=self.logger,
            entry=self.entry,
            update_interval=timedelta(minutes=1),
            api=self.api,
            access_token="test_token",
        )

    def test_async_get_projects_caching_and_force_refresh(self):
        """Test project caching and force_refresh behavior."""
        async def run():
            p1 = Project(id="p1", name="Project 1")
            p2 = Project(id="p2", name="Project 2")
            self.api.get_projects = AsyncMock(return_value=[p1])

            # Initial fetch
            projects = await self.coordinator.async_get_projects()
            self.assertEqual(len(projects), 1)
            self.assertEqual(projects[0].name, "Project 1")
            self.assertEqual(self.api.get_projects.call_count, 1)

            # Subsequent fetch should use cached projects without API call
            projects_cached = await self.coordinator.async_get_projects()
            self.assertEqual(len(projects_cached), 1)
            self.assertEqual(self.api.get_projects.call_count, 1)

            # Force refresh should make a new API call
            self.api.get_projects.return_value = [p1, p2]
            projects_refreshed = await self.coordinator.async_get_projects(force_refresh=True)
            self.assertEqual(len(projects_refreshed), 2)
            self.assertEqual(self.api.get_projects.call_count, 2)

        asyncio.run(run())

    def test_async_update_data(self):
        """Test _async_update_data fetches projects with tasks."""
        async def run():
            p1 = Project(id="p1", name="Project 1")
            pwt = ProjectWithTasks(project=p1, tasks=[])
            self.api.get_projects = AsyncMock(return_value=[p1])
            self.api.get_project_with_tasks = AsyncMock(return_value=pwt)

            data = await self.coordinator._async_update_data()
            self.assertEqual(len(data), 1)
            self.assertEqual(data[0].project.name, "Project 1")

        asyncio.run(run())


if __name__ == "__main__":
    unittest.main()
