from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity


def _format_route(pirep: dict) -> str | None:
    dpt = pirep.get("dpt_airport_id")
    arr = pirep.get("arr_airport_id")
    if dpt and arr:
        return f"{dpt} - {arr}"
    return None


def _extract_distance(pirep: dict):
    dist = pirep.get("distance")
    if isinstance(dist, dict):
        return round(dist.get("nmi", 0), 1)
    return dist


SENSORS = [
    {
        "key": "flight_time",
        "name": "Flight Hours",
        "icon": "mdi:clock-outline",
        "unit": "h",
        "state_class": SensorStateClass.TOTAL_INCREASING,
        "value_fn": lambda data: round(data["pilot"].get("flight_time", 0) / 60, 1),
    },
    {
        "key": "flights",
        "name": "Completed Flights",
        "icon": "mdi:airplane-takeoff",
        "unit": "flights",
        "state_class": SensorStateClass.TOTAL_INCREASING,
        "value_fn": lambda data: data["pilot"].get("flights", 0),
    },
    {
        "key": "curr_airport",
        "name": "Current Airport",
        "icon": "mdi:airport",
        "unit": None,
        "state_class": None,
        "value_fn": lambda data: data["pilot"].get("curr_airport"),
    },
    {
        "key": "home_airport",
        "name": "Home Airport",
        "icon": "mdi:home-map-marker",
        "unit": None,
        "state_class": None,
        "value_fn": lambda data: data["pilot"].get("home_airport"),
    },
    {
        "key": "rank",
        "name": "Rank",
        "icon": "mdi:chevron-triple-up",
        "unit": None,
        "state_class": None,
        "value_fn": lambda data: data["pilot"].get("rank", {}).get("name"),
    },
    {
        "key": "bids",
        "name": "Active Bids",
        "icon": "mdi:calendar-check",
        "unit": "bids",
        "state_class": SensorStateClass.MEASUREMENT,
        "value_fn": lambda data: len(data["pilot"].get("bids", [])),
    },
    {
        "key": "last_flight_route",
        "name": "Last Flight Route",
        "icon": "mdi:map-marker-path",
        "unit": None,
        "state_class": None,
        "value_fn": lambda data: _format_route(data.get("last_pirep", {})),
    },
    {
        "key": "last_landing_rate",
        "name": "Last Landing Rate",
        "icon": "mdi:airplane-landing",
        "unit": "ft/min",
        "state_class": SensorStateClass.MEASUREMENT,
        "value_fn": lambda data: data.get("last_pirep", {}).get("landing_rate"),
    },
    {
        "key": "last_flight_distance",
        "name": "Last Flight Distance",
        "icon": "mdi:ruler",
        "unit": "nmi",
        "state_class": SensorStateClass.MEASUREMENT,
        "value_fn": lambda data: _extract_distance(data.get("last_pirep", {})),
    },
    {
        "key": "last_flight_score",
        "name": "Last Flight Score",
        "icon": "mdi:star-check",
        "unit": None,
        "state_class": SensorStateClass.MEASUREMENT,
        "value_fn": lambda data: data.get("last_pirep", {}).get("score"),
    },
]


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Set up phpVMS sensors based on a config entry."""
    coordinator = hass.data["phpvms"][entry.entry_id]
    entities = [
        PhpVMSSensor(coordinator, entry, sensor_def) for sensor_def in SENSORS
    ]
    async_add_entities(entities)


class PhpVMSSensor(CoordinatorEntity, SensorEntity):
    """Representation of a phpVMS Sensor."""

    def __init__(self, coordinator, entry: ConfigEntry, sensor_def: dict) -> None:
        super().__init__(coordinator)
        self._sensor_def = sensor_def
        self._entry = entry
        pilot_name = coordinator.data["pilot"].get("name", "Pilot")

        self._attr_name = f"phpVMS {pilot_name} {sensor_def['name']}"
        self._attr_unique_id = f"{entry.entry_id}_{sensor_def['key']}"
        self._attr_icon = sensor_def["icon"]
        self._attr_native_unit_of_measurement = sensor_def["unit"]
        self._attr_state_class = sensor_def["state_class"]

    @property
    def native_value(self):
        return self._sensor_def["value_fn"](self.coordinator.data)

    @property
    def entity_picture(self):
        if self._sensor_def["key"] == "rank":
            return self.coordinator.data["pilot"].get("avatar")
        return None

    @property
    def extra_state_attributes(self):
        if self._sensor_def["key"] == "rank":
            pilot = self.coordinator.data["pilot"]
            return {
                "pilot_ident": pilot.get("ident"),
                "avatar_url": pilot.get("avatar"),
                "airline_logo": pilot.get("airline", {}).get("logo"),
            }
        return None

    @property
    def device_info(self):
        pilot_data = self.coordinator.data["pilot"]
        airline_name = pilot_data.get("airline", {}).get("name", "phpVMS")
        return {
            "identifiers": {("phpvms", self._entry.entry_id)},
            "name": f"{pilot_data.get('name', 'Pilot')} ({airline_name})",
            "manufacturer": "phpVMS",
            "model": "Pilot Profile",
        }

