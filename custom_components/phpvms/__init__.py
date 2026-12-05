from datetime import timedelta
import logging
import async_timeout

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

_LOGGER = logging.getLogger(__name__)
PLATFORMS = ["sensor"]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up phpVMS from a config entry."""
    url = entry.data["url"].rstrip("/")
    api_key = entry.options.get("api_key", entry.data["api_key"])
    scan_interval = entry.options.get(
        "scan_interval", entry.data.get("scan_interval", 60)
    )
    use_disposable = entry.options.get(
        "use_disposable", entry.data.get("use_disposable", False)
    )
    disposable_key = entry.options.get(
        "disposable_key", entry.data.get("disposable_key", "")
    )

    session = async_get_clientsession(hass)

    async def async_update_data():
        """Fetch pilot, last PIREP, and optional Disposable data from phpVMS."""
        headers = {
            "X-API-Key": api_key,
            "Accept": "application/json",
        }
        try:
            async with async_timeout.timeout(15):
                # 1. Fetch Pilot Profile
                async with session.get(f"{url}/api/user", headers=headers) as resp:
                    if resp.status == 401:
                        raise UpdateFailed("Invalid API key")
                    if resp.status != 200:
                        raise UpdateFailed(f"HTTP error: {resp.status}")
                    json_data = await resp.json()
                    pilot_data = json_data.get("data", {})

                # 2. Fetch Last PIREP if available
                last_pirep = {}
                last_pirep_id = pilot_data.get("last_pirep_id")
                if last_pirep_id:
                    async with session.get(
                        f"{url}/api/pireps/{last_pirep_id}", headers=headers
                    ) as pirep_resp:
                        if pirep_resp.status == 200:
                            pirep_json = await pirep_resp.json()
                            last_pirep = pirep_json.get("data", {})

                # 3. Optional Disposable Basic API Balance fetch (/dbapi/roster)
                disposable_balance = None
                if use_disposable and disposable_key:
                    pilot_id = pilot_data.get("id")
                    db_headers = {
                        "Content-Type": "application/json",
                        "x-service-key": disposable_key,
                        "x-roster-type": "full",
                    }
                    try:
                        async with session.get(
                            f"{url}/dbapi/roster", headers=db_headers
                        ) as db_resp:
                            if db_resp.status == 200:
                                db_json = await db_resp.json()
                                roster_list = db_json.get("data", db_json)
                                if isinstance(roster_list, list):
                                    for pilot in roster_list:
                                        if pilot.get("id") == pilot_id:
                                            disposable_balance = pilot.get("balance")
                                            break
                    except Exception as db_err:
                        _LOGGER.debug("Disposable API fetch failed: %s", db_err)

                return {
                    "pilot": pilot_data,
                    "last_pirep": last_pirep,
                    "disposable_balance": disposable_balance,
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
