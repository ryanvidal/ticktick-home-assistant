"""Tests for TickTick config flow."""

import asyncio
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

import tests  # Initializes mocks and sys.path

from custom_components.ticktick.config_flow import OAuth2FlowHandler
from custom_components.ticktick.const import (
    AUTH_TYPE_TOKEN,
    CONF_ACCESS_TOKEN,
    CONF_AUTH_TYPE,
)


class TestTickTickConfigFlow(unittest.TestCase):
    """Test suite for OAuth2FlowHandler supporting both token and OAuth2."""

    def setUp(self):
        """Set up test handler."""
        self.handler = OAuth2FlowHandler()
        self.handler.hass = MagicMock()

    def test_step_user_shows_menu(self):
        """Test async_step_user shows menu with token and oauth2 options."""
        self.handler.async_show_menu = MagicMock()

        asyncio.run(self.handler.async_step_user())

        self.handler.async_show_menu.assert_called_once_with(
            step_id="user",
            menu_options=["token", "oauth2"],
        )

    def test_step_token_show_form(self):
        """Test async_step_token displays input form when no input provided."""
        self.handler.async_show_form = MagicMock()

        asyncio.run(self.handler.async_step_token(user_input=None))

        self.handler.async_show_form.assert_called_once()
        call_kwargs = self.handler.async_show_form.call_args[1]
        self.assertEqual(call_kwargs["step_id"], "token")
        self.assertEqual(call_kwargs["errors"], {})

    def test_step_token_valid_token_creates_entry(self):
        """Test async_step_token creates entry when API verification succeeds."""
        self.handler.async_create_entry = MagicMock()

        with patch(
            "custom_components.ticktick.config_flow.TickTickAPIClient.get_projects",
            new_callable=AsyncMock,
        ) as mock_get_projects:
            mock_get_projects.return_value = [{"id": "p1"}]

            asyncio.run(
                self.handler.async_step_token(
                    user_input={CONF_ACCESS_TOKEN: "valid_secret_token_123"}
                )
            )

            self.handler.async_create_entry.assert_called_once_with(
                title="TickTick",
                data={
                    CONF_AUTH_TYPE: AUTH_TYPE_TOKEN,
                    CONF_ACCESS_TOKEN: "valid_secret_token_123",
                },
            )

    def test_step_token_invalid_token_shows_error(self):
        """Test async_step_token surfaces invalid_auth error on API failure."""
        self.handler.async_show_form = MagicMock()

        with patch(
            "custom_components.ticktick.config_flow.TickTickAPIClient.get_projects",
            new_callable=AsyncMock,
        ) as mock_get_projects:
            mock_get_projects.side_effect = Exception("401 Unauthorized")

            with self.assertLogs("custom_components.ticktick.config_flow", level="ERROR"):
                asyncio.run(
                    self.handler.async_step_token(
                        user_input={CONF_ACCESS_TOKEN: "bad_token"}
                    )
                )

            self.handler.async_show_form.assert_called_once()
            call_kwargs = self.handler.async_show_form.call_args[1]
            self.assertEqual(call_kwargs["errors"], {"base": "invalid_auth"})

    def test_step_oauth2_delegates_to_super(self):
        """Test async_step_oauth2 delegates to super implementation."""
        with patch(
            "homeassistant.helpers.config_entry_oauth2_flow.AbstractOAuth2FlowHandler.async_step_user",
            new_callable=AsyncMock,
        ) as mock_super_step:
            mock_super_step.return_value = {"type": "external"}

            res = asyncio.run(self.handler.async_step_oauth2())
            mock_super_step.assert_called_once()
            self.assertEqual(res, {"type": "external"})


if __name__ == "__main__":
    unittest.main()
