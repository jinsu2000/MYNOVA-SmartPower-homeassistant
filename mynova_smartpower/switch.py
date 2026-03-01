"""Switch platform for MYNOVA SmartPower."""
from homeassistant.components.switch import SwitchEntity
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import DOMAIN, MynovaSmartPowerCoordinator

async def async_setup_platform(hass: HomeAssistant, config, async_add_entities, discovery_info=None):
    """Set up the switch platform."""
    if discovery_info is None:
        return

    coordinator = hass.data[DOMAIN]
    async_add_entities([MynovaSmartPowerSwitch(coordinator)])

async def async_setup_entry(hass: HomeAssistant, entry, async_add_entities):
    """Set up the switch platform from a config entry."""
    coordinator = hass.data[DOMAIN]
    async_add_entities([MynovaSmartPowerSwitch(coordinator)])

class MynovaSmartPowerSwitch(CoordinatorEntity, SwitchEntity):
    """MYNOVA SmartPower switch entity."""

    def __init__(self, coordinator: MynovaSmartPowerCoordinator):
        """Initialize the switch entity."""
        super().__init__(coordinator)
        self._name = f"{coordinator.name} Power"
        self._unique_id = f"{coordinator.host}_power"

    @property
    def name(self):
        """Return the name of the switch."""
        return self._name

    @property
    def unique_id(self):
        """Return the unique ID of the switch."""
        return self._unique_id

    @property
    def is_on(self):
        """Return true if the switch is on."""
        if self.coordinator.data:
            return self.coordinator.data["psu_settings"].get("POWER_SW", False)
        return False

    async def async_turn_on(self, **kwargs):
        """Turn the switch on."""
        await self.coordinator.async_set_power(True)

    async def async_turn_off(self, **kwargs):
        """Turn the switch off."""
        await self.coordinator.async_set_power(False)

    @property
    def icon(self):
        """Return the icon of the switch."""
        return "mdi:power"