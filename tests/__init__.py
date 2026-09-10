"""Test setup and mock environment for TickTick Home Assistant integration tests."""

from enum import Enum
import os
import sys
from unittest.mock import MagicMock

# Ensure repo root is on sys.path
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)


# =========================================================================
# Custom Mock Base Classes (avoid MagicMock metaclass conflicts)
# =========================================================================

class MockCoordinatorEntity:
    """Mock base class for CoordinatorEntity."""

    def __init__(self, coordinator=None, **kwargs):
        self.coordinator = coordinator

    def __class_getitem__(cls, item):
        return cls

    def _handle_coordinator_update(self) -> None:
        pass

    async def async_added_to_hass(self) -> None:
        pass


class MockTodoListEntity:
    """Mock base class for TodoListEntity."""
    pass


class MockTodoItem:
    """Mock TodoItem dataclass."""

    def __init__(
        self,
        uid: str | None = None,
        summary: str = "",
        status: str | None = None,
        due=None,
        description: str | None = None,
    ):
        self.uid = uid
        self.summary = summary
        self.status = status
        self.due = due
        self.description = description


class MockDataUpdateCoordinator:
    """Mock base class for DataUpdateCoordinator."""

    def __init__(self, hass, logger, config_entry=None, name=None, update_interval=None, **kwargs):
        self.hass = hass
        self.logger = logger
        self.config_entry = config_entry
        self.name = name
        self.update_interval = update_interval
        self.data = None

    def __class_getitem__(cls, item):
        return cls

    async def async_config_entry_first_refresh(self):
        pass

    async def async_refresh(self):
        pass


class MockUpdateFailed(Exception):
    """Mock UpdateFailed exception."""
    pass


class MockAbstractOAuth2FlowHandler:
    """Mock base class for AbstractOAuth2FlowHandler."""

    def __init_subclass__(cls, domain=None, **kwargs):
        super().__init_subclass__(**kwargs)
        if domain is not None:
            cls.DOMAIN = domain

    def __init__(self):
        self.hass = None

    async def async_step_user(self, user_input=None):
        return {}

    def async_show_menu(self, **kwargs):
        return kwargs

    def async_show_form(self, **kwargs):
        return kwargs

    def async_create_entry(self, **kwargs):
        return kwargs


# =========================================================================
# Build Mock Module Hierarchy
# =========================================================================

def _create_module_mock(name: str) -> MagicMock:
    m = MagicMock()
    sys.modules[name] = m
    return m


homeassistant = _create_module_mock("homeassistant")
ha_core = _create_module_mock("homeassistant.core")
homeassistant.core = ha_core

ha_util = _create_module_mock("homeassistant.util")
homeassistant.util = ha_util
ha_util_dt = _create_module_mock("homeassistant.util.dt")
ha_util.dt = ha_util_dt

ha_components = _create_module_mock("homeassistant.components")
homeassistant.components = ha_components
ha_components_http = _create_module_mock("homeassistant.components.http")
ha_components.http = ha_components_http
ha_components_todo = _create_module_mock("homeassistant.components.todo")
ha_components.todo = ha_components_todo

ha_helpers = _create_module_mock("homeassistant.helpers")
homeassistant.helpers = ha_helpers
ha_helpers_aiohttp = _create_module_mock("homeassistant.helpers.aiohttp_client")
ha_helpers.aiohttp_client = ha_helpers_aiohttp
ha_helpers_oauth2 = _create_module_mock("homeassistant.helpers.config_entry_oauth2_flow")
ha_helpers.config_entry_oauth2_flow = ha_helpers_oauth2
ha_helpers_platform = _create_module_mock("homeassistant.helpers.entity_platform")
ha_helpers.entity_platform = ha_helpers_platform
ha_helpers_coordinator = _create_module_mock("homeassistant.helpers.update_coordinator")
ha_helpers.update_coordinator = ha_helpers_coordinator

ha_config_entries = _create_module_mock("homeassistant.config_entries")
homeassistant.config_entries = ha_config_entries
ha_const = _create_module_mock("homeassistant.const")
homeassistant.const = ha_const

_create_module_mock("aiohttp")
_create_module_mock("voluptuous")


# =========================================================================
# Attach Classes & Enums to Mock Hierarchy
# =========================================================================

ha_helpers_coordinator.CoordinatorEntity = MockCoordinatorEntity
ha_helpers_coordinator.DataUpdateCoordinator = MockDataUpdateCoordinator
ha_helpers_coordinator.UpdateFailed = MockUpdateFailed

ha_core.callback = lambda func: func
homeassistant.core.callback = ha_core.callback

ha_helpers_oauth2.AbstractOAuth2FlowHandler = MockAbstractOAuth2FlowHandler

ha_components_todo.TodoListEntity = MockTodoListEntity
ha_components_todo.TodoItem = MockTodoItem

ha_util_dt.get_default_time_zone.return_value = None
ha_util_dt.as_local.side_effect = lambda dt: dt


class MockPlatform(str, Enum):
    TODO = "todo"
ha_const.Platform = MockPlatform


class MockSupportsResponse(Enum):
    NONE = "none"
    ONLY = "only"
    OPTIONAL = "optional"
ha_core.SupportsResponse = MockSupportsResponse


class MockTodoItemStatus(str, Enum):
    NEEDS_ACTION = "needs_action"
    COMPLETED = "completed"
ha_components_todo.TodoItemStatus = MockTodoItemStatus


class MockTodoListEntityFeature:
    CREATE_TODO_ITEM = 1
    DELETE_TODO_ITEM = 2
    UPDATE_TODO_ITEM = 4
    MOVE_TODO_ITEM = 8
    SET_DUE_DATE_ON_ITEM = 16
    SET_DUE_DATETIME_ON_ITEM = 32
    SET_DESCRIPTION_ON_ITEM = 64
ha_components_todo.TodoListEntityFeature = MockTodoListEntityFeature


class MockSchema:
    def __init__(self, schema):
        self.schema = schema
    def __call__(self, val):
        return val

sys.modules["voluptuous"].Schema = MockSchema
sys.modules["voluptuous"].Required = lambda k: k
sys.modules["voluptuous"].Optional = lambda k: k
