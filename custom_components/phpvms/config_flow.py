import async_timeout
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession

DATA_SCHEMA = vol.Schema(
    {
        vol.Required("url", default="https://"): str,
        vol.Required("api_key"): str,
        vol.Optional("scan_interval", default=60): vol.All(
            vol.Coerce(int), vol.Range(min=15, max=3600)
        ),
        vol.Optional("use_disposable", default=False): bool,
    }
)


class PhpVMSConfigFlow(config_entries.ConfigFlow, domain="phpvms"):
    """Handle a config flow for phpVMS Pilot Tracker."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}

        if user_input is not None:
            url = user_input["url"].rstrip("/")
            api_key = user_input["api_key"]
            session = async_get_clientsession(self.hass)

            try:
                async with async_timeout.timeout(10):
                    headers = {"X-API-Key": api_key, "Accept": "application/json"}
                    async with session.get(f"{url}/api/user", headers=headers) as resp:
                        if resp.status == 200:
                            data = await resp.json()
                            pilot_data = data.get("data", {})
                            pilot_name = pilot_data.get("name", "Unknown Pilot")
                            airline_icao = pilot_data.get("airline", {}).get(
                                "icao", "phpVMS"
                            )
                            title = f"{airline_icao} - {pilot_name}"

                            await self.async_set_unique_id(
                                f"{url}_{pilot_data.get('id')}"
                            )
                            self._abort_if_unique_id_configured()

                            return self.async_create_entry(title=title, data=user_input)
                        elif resp.status == 401:
                            errors["base"] = "invalid_auth"
                        else:
                            errors["base"] = "cannot_connect"
            except Exception:
                errors["base"] = "cannot_connect"

        return self.async_show_form(
            step_id="user", data_schema=DATA_SCHEMA, errors=errors
        )
