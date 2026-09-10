"""Config flow for TickTick Integration."""

import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlowResult
from homeassistant.helpers import aiohttp_client, config_entry_oauth2_flow

from .const import (
    AUTH_TYPE_OAUTH2,
    AUTH_TYPE_TOKEN,
    CONF_ACCESS_TOKEN,
    CONF_AUTH_TYPE,
    DOMAIN,
)
from .ticktick_api_python.ticktick_api import TickTickAPIClient

_LOGGER = logging.getLogger(__name__)


class OAuth2FlowHandler(
    config_entry_oauth2_flow.AbstractOAuth2FlowHandler, domain=DOMAIN
):
    """Config flow to handle TickTick Integration OAuth2 or Personal API Token."""

    DOMAIN = DOMAIN

    @property
    def logger(self) -> logging.Logger:
        """Return logger."""
        return _LOGGER

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle a flow start with auth method selection."""
        return self.async_show_menu(
            step_id="user",
            menu_options=["token", "oauth2"],
        )

    async def async_step_token(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle Personal API Token authentication."""
        errors: dict[str, str] = {}
        if user_input is not None:
            token = user_input[CONF_ACCESS_TOKEN].strip()
            session = aiohttp_client.async_get_clientsession(self.hass)
            client = TickTickAPIClient(token, session)
            try:
                # Validate token by calling get_projects
                await client.get_projects(returnAsJson=True)
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Error validating TickTick API token")
                errors["base"] = "invalid_auth"
            else:
                return self.async_create_entry(
                    title="TickTick",
                    data={
                        CONF_AUTH_TYPE: AUTH_TYPE_TOKEN,
                        CONF_ACCESS_TOKEN: token,
                    },
                )

        return self.async_show_form(
            step_id="token",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_ACCESS_TOKEN): str,
                }
            ),
            errors=errors,
        )

    async def async_step_oauth2(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Proceed with standard OAuth2 authentication."""
        return await super().async_step_user(user_input)

