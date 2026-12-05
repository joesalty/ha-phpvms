from datetime import timedelta
import logging
from pathlib import Path
import async_timeout

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

_LOGGER = logging.getLogger(__name__)
PLATFORMS = ["sensor"]
CARD_URL = "/phpvms_static/phpvms-pilot-card.js"


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Register the custom Lovelace card static path and JS."""
    card_path = Path(__file__).parent / "www" / "phpvms-pilot-card.js"
    if card_path.exists():
        await hass.http.async_register_static_paths(
            [StaticPathConfig(CARD_URL, str(card_path), cache_headers=False)]
        )
        add_extra_js_url(hass, CARD_URL)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up phpVMS from a config entry."""
    url = entry.data["url"].rstrip("/")
    api_key = entry.options.get("api_key", entry.data["api_key"])
    scan_interval = entry.options.get(
        "scan_interval", entry.data.get("scan_interval", 60)
    )

    session = async_get_clientsession(hass)

    async def async_update_data():
        """Fetch pilot and last PIREP data from phpVMS API."""
        headers = {
            "X-API-Key": api_key,
            "Accept": "application/json",
        }
        try:
            async with async_timeout.timeout(15):
                async with session.get(f"{url}/api/user", headers=headers) as resp:
                    if resp.status == 401:
                        raise UpdateFailed("Invalid API key")
                    if resp.status != 200:
                        raise UpdateFailed(f"HTTP error: {resp.status}")
                    json_data = await resp.json()
                    pilot_data = json_data.get("data", {})

                last_pirep = {}
                last_pirep_id = pilot_data.get("last_pirep_id")
                if last_pirep_id:
                    async with session.get(
                        f"{url}/api/pireps/{last_pirep_id}", headers=headers
                    ) as pirep_resp:
                        if pirep_resp.status == 200:
                            pirep_json = await pirep_resp.json()
                            last_pirep = pirep_json.get("data", {})

                return {
                    "pilot": pilot_data,
                    "last_pirep": last_pirep,
                }
        except Exception as err:
            raise UpdateFailed(f"Error communicating with phpVMS API: {err}") from err

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name="phpvms_pilot",
        update_method=async_update_data,
        update_interval=timedelta(seconds=scan_interval),
    )

    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault("phpvms", {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    entry.async_on_unload(entry.add_update_listener(update_listener))

    return True


async def update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload integration when options are updated."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data["phpvms"].pop(entry.entry_id)
    return unload_ok
