from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

SENSORS = [
    {
        "key": "flight_time",
        "name": "Flight Hours",
        "icon": "mdi:clock-outline",
        "unit": "h",
        "state_class": SensorStateClass.TOTAL_INCREASING,
        "value_fn": lambda data: round(data.get("flight_time", 0) / 60, 1),
    },
    {
        "key": "flights",
        "name": "Completed Flights",
        "icon": "mdi:airplane-takeoff",
        "unit": "flights",
        "state_class": SensorStateClass.TOTAL_INCREASING,
        "value_fn": lambda data: data.get("flights", 0),
    },
    {
        "key": "curr_airport",
        "name": "Current Airport",
        "icon": "mdi:airport",
        "unit": None,
        "state_class": None,
        "value_fn": lambda data: data.get("curr_airport"),
    },
    {
        "key": "home_airport",
        "name": "Home Airport",
        "icon": "mdi:home-map-marker",
        "unit": None,
        "state_class": None,
        "value_fn": lambda data: data.get("home_airport"),
    },
    {
        "key": "rank",
        "name": "Rank",
        "icon": "mdi:chevron-triple-up",
        "unit": None,
        "state_class": None,
        "value_fn": lambda data: data.get("rank", {}).get("name"),
    },
    {
        "key": "balance",
        "name": "Balance",
        "icon": "mdi:cash",
        "unit": None,
        "state_class": SensorStateClass.MEASUREMENT,
        "value_fn": lambda data: data.get("balance", 0),
    },
    {
        "key": "bids",
        "name": "Active Bids",
        "icon": "mdi:calendar-check",
        "unit": "bids",
        "state_class": SensorStateClass.MEASUREMENT,
        "value_fn": lambda data: len(data.get("bids", [])),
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
        pilot_name = coordinator.data.get("name", "Pilot")

        self._attr_name = f"phpVMS {pilot_name} {sensor_def['name']}"
        self._attr_unique_id = f"{entry.entry_id}_{sensor_def['key']}"
        self._attr_icon = sensor_def["icon"]
        self._attr_native_unit_of_measurement = sensor_def["unit"]
        self._attr_state_class = sensor_def["state_class"]

    @property
    def native_value(self):
        return self._sensor_def["value_fn"](self.coordinator.data)

    @property
    def device_info(self):
        pilot_data = self.coordinator.data
        airline_name = pilot_data.get("airline", {}).get("name", "phpVMS")
        return {
            "identifiers": {("phpvms", self._entry.entry_id)},
            "name": f"{pilot_data.get('name', 'Pilot')} ({airline_name})",
            "manufacturer": "phpVMS",
            "model": "Pilot Profile",
        }
