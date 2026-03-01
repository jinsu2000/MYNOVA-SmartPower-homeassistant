"""MYNOVA SmartPower component for Home Assistant."""
import asyncio
import logging
from datetime import timedelta, datetime

import aiohttp
import voluptuous as vol
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

_LOGGER = logging.getLogger(__name__)

DOMAIN = "mynova_smartpower"

CONFIG_SCHEMA = vol.Schema(
    {
        DOMAIN: vol.Schema(
            {
                vol.Required(CONF_HOST): cv.string,
                vol.Optional(CONF_NAME, default="MYNOVA SmartPower"): cv.string,
            }
        )
    },
    extra=vol.ALLOW_EXTRA,
)

PLATFORMS = ["switch", "sensor"]

async def async_setup(hass: HomeAssistant, config: dict):
    """Set up the MYNOVA SmartPower component."""
    if DOMAIN not in config:
        return True

    conf = config[DOMAIN]
    host = conf[CONF_HOST]
    name = conf[CONF_NAME]

    # Create a session for HTTP requests
    session = async_get_clientsession(hass)

    # Create coordinator
    coordinator = MynovaSmartPowerCoordinator(hass, session, host, name)

    # Store coordinator in hass data
    hass.data[DOMAIN] = coordinator

    # Set up platforms
    for platform in PLATFORMS:
        hass.async_create_task(
            hass.helpers.discovery.async_load_platform(platform, DOMAIN, {}, config)
        )

    return True

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry):
    """Set up MYNOVA SmartPower from a config entry."""
    host = entry.data[CONF_HOST]
    name = entry.data.get(CONF_NAME, "MYNOVA SmartPower")

    # Create a session for HTTP requests
    session = async_get_clientsession(hass)

    # Create coordinator
    coordinator = MynovaSmartPowerCoordinator(hass, session, host, name)

    # Store coordinator in hass data
    hass.data[DOMAIN] = coordinator

    # Set up platforms
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry):
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data.pop(DOMAIN)
    return unload_ok

class MynovaSmartPowerCoordinator(DataUpdateCoordinator):
    """Coordinator to update MYNOVA SmartPower data."""

    def __init__(self, hass, session, host, name):
        """Initialize coordinator."""
        self.session = session
        self.host = host
        self.name = name
        # 处理主机地址，确保格式正确
        host_clean = host.strip()
        if host_clean.startswith(('http://', 'https://')):
            # 如果包含协议前缀，移除它
            host_clean = host_clean.split('://', 1)[1]
        # 移除尾部的斜杠
        host_clean = host_clean.rstrip('/')
        self.base_url = f"http://{host_clean}/api"
        
        # 能量计算相关变量
        self.last_update_time = None
        self.current_energy = 0.0  # 当前能量使用量（kWh）
        self.monthly_energy = 0.0  # 本月能量使用量（kWh）
        self.last_month_energy = 0.0  # 上月能量使用量（kWh）
        self.current_month = None  # 当前月份

        super().__init__(
            hass,
            _LOGGER,
            name=name,
            update_interval=timedelta(seconds=30),
        )

    async def _async_update_data(self):
        """Fetch data from MYNOVA SmartPower."""
        try:
            async with self.session.get(f"{self.base_url}/psuinfo") as response:
                if response.status != 200:
                    raise UpdateFailed(f"Error fetching PSU info: {response.status}")
                psu_info = await response.json()

            async with self.session.get(f"{self.base_url}/psusetting") as response:
                if response.status != 200:
                    raise UpdateFailed(f"Error fetching PSU settings: {response.status}")
                psu_settings = await response.json()

            # 计算能量使用量
            current_time = datetime.now()
            current_month = current_time.month
            
            # 获取输入功率（单位：W）
            input_power = 0.0
            if "READ_PIN" in psu_info:
                try:
                    input_power = float(psu_info["READ_PIN"])
                except (ValueError, TypeError):
                    pass
            
            # 计算能量使用量
            if self.last_update_time is not None:
                # 计算时间差（小时）
                time_diff = (current_time - self.last_update_time).total_seconds() / 3600.0
                # 计算能量使用量（kWh）
                energy_used = (input_power / 1000.0) * time_diff
                # 更新总能量使用量
                self.current_energy += energy_used
                
                # 检查月份是否变化
                if self.current_month is not None and current_month != self.current_month:
                    # 月份变化，将本月能量转移到上月
                    self.last_month_energy = self.monthly_energy
                    self.monthly_energy = 0.0
                
                # 更新本月能量使用量
                self.monthly_energy += energy_used
            
            # 更新时间和月份
            self.last_update_time = current_time
            self.current_month = current_month
            
            # 将能量数据添加到返回结果中
            psu_info["monthly_energy"] = round(self.monthly_energy, 2)
            psu_info["last_month_energy"] = round(self.last_month_energy, 2)

            return {"psu_info": psu_info, "psu_settings": psu_settings}
        except Exception as err:
            raise UpdateFailed(f"Error fetching data: {err}")

    async def async_set_power(self, power_on):
        """Set power on/off."""
        try:
            async with self.session.put(
                f"{self.base_url}/psupower",
                json={"POWER_ON": power_on},
                headers={"Content-Type": "application/json"},
            ) as response:
                if response.status != 200:
                    raise Exception(f"Error setting power: {response.status}")
                await response.json()
                # Force update after setting power
                await self.async_request_refresh()
        except Exception as err:
            _LOGGER.error(f"Error setting power: {err}")
            raise

    async def async_set_fan_speed(self, fan_speed):
        """Set fan speed."""
        try:
            async with self.session.put(
                f"{self.base_url}/psufan",
                json={"FAN_SPEED": fan_speed},
                headers={"Content-Type": "application/json"},
            ) as response:
                if response.status != 200:
                    raise Exception(f"Error setting fan speed: {response.status}")
                await response.json()
                # Force update after setting fan speed
                await self.async_request_refresh()
        except Exception as err:
            _LOGGER.error(f"Error setting fan speed: {err}")
            raise