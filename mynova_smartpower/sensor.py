"""Sensor platform for MYNOVA SmartPower."""
from homeassistant.components.sensor import (
    SensorEntity, 
    SensorStateClass,
)
from homeassistant.const import (
    CONF_NAME,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import DOMAIN, MynovaSmartPowerCoordinator

async def async_setup_platform(hass: HomeAssistant, config, async_add_entities, discovery_info=None):
    """Set up the sensor platform."""
    if discovery_info is None:
        return

    coordinator = hass.data[DOMAIN]
    entities = []

    # Add sensor entities
    entities.append(MynovaSmartPowerSensor(
        coordinator, "input_voltage", "Input Voltage", "voltage", "V", "READ_VIN"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "input_current", "Input Current", "current", "A", "READ_IIN"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "input_power", "Input Power", "power", "W", "READ_PIN"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "output_voltage", "Output Voltage", "voltage", "V", "READ_VOUT"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "output_current", "Output Current", "current", "A", "READ_IOUT"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "output_power", "Output Power", "power", "W", "READ_POUT"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "temperature_1", "Temperature 1", "temperature", "°C", "READ_TEMPERATURE_1"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "temperature_2", "Temperature 2", "temperature", "°C", "READ_TEMPERATURE_2"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "temperature_3", "Temperature 3", "temperature", "°C", "READ_TEMPERATURE_3"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "fan_speed", "Fan Speed", None, "RPM", "READ_FAN_SPEED_1"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "run_time", "Run Time", None, "seconds", "RUN_TIME", "psu_settings"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "monthly_energy", "Monthly Energy", "energy", "kWh", "monthly_energy"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "last_month_energy", "Last Month Energy", "energy", "kWh", "last_month_energy"
    ))

    async_add_entities(entities)

async def async_setup_entry(hass: HomeAssistant, entry, async_add_entities):
    """Set up the sensor platform from a config entry."""
    coordinator = hass.data[DOMAIN]
    entities = []

    # Add sensor entities
    entities.append(MynovaSmartPowerSensor(
        coordinator, "input_voltage", "Input Voltage", "voltage", "V", "READ_VIN"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "input_current", "Input Current", "current", "A", "READ_IIN"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "input_power", "Input Power", "power", "W", "READ_PIN"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "output_voltage", "Output Voltage", "voltage", "V", "READ_VOUT"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "output_current", "Output Current", "current", "A", "READ_IOUT"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "output_power", "Output Power", "power", "W", "READ_POUT"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "temperature_1", "Temperature 1", "temperature", "°C", "READ_TEMPERATURE_1"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "temperature_2", "Temperature 2", "temperature", "°C", "READ_TEMPERATURE_2"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "temperature_3", "Temperature 3", "temperature", "°C", "READ_TEMPERATURE_3"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "fan_speed", "Fan Speed", None, "RPM", "READ_FAN_SPEED_1"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "run_time", "Run Time", None, "seconds", "RUN_TIME", "psu_settings"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "monthly_energy", "Monthly Energy", "energy", "kWh", "monthly_energy"
    ))
    entities.append(MynovaSmartPowerSensor(
        coordinator, "last_month_energy", "Last Month Energy", "energy", "kWh", "last_month_energy"
    ))

    async_add_entities(entities)

class MynovaSmartPowerSensor(CoordinatorEntity, SensorEntity):
    """MYNOVA SmartPower sensor entity."""

    def __init__(self, coordinator: MynovaSmartPowerCoordinator, sensor_id, name, device_class, unit, json_key, data_source="psu_info"):
        """Initialize the sensor entity."""
        super().__init__(coordinator)
        self._sensor_id = sensor_id
        self._name = f"{coordinator.name} {name}"
        self._unique_id = f"{coordinator.host}_{sensor_id}"
        self._device_class = device_class
        self._unit = unit
        self._json_key = json_key
        self._data_source = data_source

    @property
    def name(self):
        """Return the name of the sensor."""
        return self._name

    @property
    def unique_id(self):
        """Return the unique ID of the sensor."""
        return self._unique_id

    @property
    def device_class(self):
        """Return the device class of the sensor."""
        return self._device_class

    @property
    def state_class(self):
        """Return the state class of the sensor."""
        return SensorStateClass.MEASUREMENT

    @property
    def unit_of_measurement(self):
        """Return the unit of measurement of the sensor."""
        return self._unit

    @property
    def state(self):
        """Return the state of the sensor."""
        if self.coordinator.data:
            data = self.coordinator.data.get(self._data_source, {})
            value = data.get(self._json_key)
            if value is not None:
                # Convert string values to float if necessary
                if isinstance(value, str):
                    try:
                        return float(value)
                    except ValueError:
                        return value
                return value
        return None

    @property
    def icon(self):
        """Return the icon of the sensor."""
        if self._device_class == "voltage":
            return "mdi:flash"
        elif self._device_class == "current":
            return "mdi:current-ac"
        elif self._device_class == "power":
            return "mdi:power"
        elif self._device_class == "temperature":
            return "mdi:thermometer"
        elif self._sensor_id == "fan_speed":
            return "mdi:fan"
        elif self._sensor_id == "run_time":
            return "mdi:clock"
        return "mdi:gauge"