import async_timeout
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession

DATA_SCHEMA = vol.Schema(
    {
        vol.Required("url", default="https://"): str,
        vol.Required("api_key"): str,
        vol.Optional("scan_interval", default=60): vol.All(
            vol.Coerce(int), vol.Range(min=15, max=3600)
        ),
        vol.Optional("use_disposable", default=False): bool,
        vol.Optional("disposable_key", default=""): str,
    }
)


class PhpVMSConfigFlow(config_entries.ConfigFlow, domain="phpvms"):
    """Handle a config flow for phpVMS Pilot Tracker."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: config_entries.ConfigEntry):
        """Return the options flow."""
        return PhpVMSOptionsFlow()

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


class PhpVMSOptionsFlow(config_entries.OptionsFlow):
    """Handle options flow for phpVMS Pilot Tracker."""

    async def async_step_init(self, user_input=None):
        """Manage the options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        current_api_key = self.config_entry.options.get(
            "api_key", self.config_entry.data.get("api_key", "")
        )
        current_interval = self.config_entry.options.get(
            "scan_interval", self.config_entry.data.get("scan_interval", 60)
        )
        current_disposable = self.config_entry.options.get(
            "use_disposable", self.config_entry.data.get("use_disposable", False)
        )
        current_disposable_key = self.config_entry.options.get(
            "disposable_key", self.config_entry.data.get("disposable_key", "")
        )

        options_schema = vol.Schema(
            {
                vol.Required("api_key", default=current_api_key): str,
                vol.Optional("scan_interval", default=current_interval): vol.All(
                    vol.Coerce(int), vol.Range(min=15, max=3600)
                ),
                vol.Optional("use_disposable", default=current_disposable): bool,
                vol.Optional("disposable_key", default=current_disposable_key): str,
            }
        )

        return self.async_show_form(step_id="init", data_schema=options_schema)
