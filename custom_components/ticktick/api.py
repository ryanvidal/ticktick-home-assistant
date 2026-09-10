"""API for TickTick Integration bound to Home Assistant OAuth or Personal API Token."""

from aiohttp import ClientSession

from homeassistant.helpers import config_entry_oauth2_flow


class AsyncConfigEntryAuth:
    """Provide TickTick Integration authentication tied to an OAuth2 based config entry."""

    def __init__(
        self,
        websession: ClientSession,
        oauth_session: config_entry_oauth2_flow.OAuth2Session,
    ) -> None:
        """Initialize TickTick Integration auth."""
        self._websession = websession  # Store the web session for later use
        self._oauth_session = oauth_session

    async def async_get_access_token(self) -> str:
        """Return a valid access token."""
        await self._oauth_session.async_ensure_token_valid()
        return self._oauth_session.token["access_token"]


class AsyncTokenAuth:
    """Provide TickTick authentication tied to a Personal API Token."""

    def __init__(
        self,
        websession: ClientSession,
        access_token: str,
    ) -> None:
        """Initialize TickTick token auth."""
        self._websession = websession
        self._access_token = access_token

    async def async_get_access_token(self) -> str:
        """Return access token."""
        return self._access_token

