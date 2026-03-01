"""Config flow for MYNOVA SmartPower component."""
import logging
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_NAME
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult

from . import DOMAIN

_LOGGER = logging.getLogger(__name__)

class MynovaSmartPowerConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Config flow for MYNOVA SmartPower."""

    VERSION = 1
    CONNECTION_CLASS = config_entries.CONN_CLASS_LOCAL_POLL

    async def async_step_user(self, user_input=None) -> FlowResult:
        """Handle the initial step."""
        errors = {}

        if user_input is not None:
            # Validate the input
            host = user_input[CONF_HOST]
            name = user_input.get(CONF_NAME, "MYNOVA SmartPower")

            # 处理主机地址，确保格式正确
            host_clean = host.strip()
            if host_clean.startswith(('http://', 'https://')):
                # 如果包含协议前缀，移除它
                host_clean = host_clean.split('://', 1)[1]
            # 移除尾部的斜杠
            host_clean = host_clean.rstrip('/')

            # Check if already configured
            for entry in self._async_current_entries():
                entry_host = entry.data.get(CONF_HOST)
                # 处理已存储的主机地址，确保比较时格式一致
                entry_host_clean = entry_host.strip()
                if entry_host_clean.startswith(('http://', 'https://')):
                    entry_host_clean = entry_host_clean.split('://', 1)[1]
                entry_host_clean = entry_host_clean.rstrip('/')
                if entry_host_clean == host_clean:
                    return self.async_abort(reason="already_configured")

            # Create the config entry
            return self.async_create_entry(
                title=name,
                data={
                    CONF_HOST: host_clean,
                    CONF_NAME: name,
                },
            )

        # Show the form
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_HOST): str,
                    vol.Optional(CONF_NAME, default="MYNOVA SmartPower"): str,
                }
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Get the options flow for this handler."""
        return MynovaSmartPowerOptionsFlowHandler(config_entry)

class MynovaSmartPowerOptionsFlowHandler(config_entries.OptionsFlow):
    """Options flow for MYNOVA SmartPower."""

    def __init__(self, config_entry):
        """Initialize options flow."""
        self.config_entry = config_entry

    async def async_step_init(self, user_input=None) -> FlowResult:
        """Handle options flow."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        # Show the form
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_NAME, default=self.config_entry.data.get(CONF_NAME, "MYNOVA SmartPower")): str,
                }
            ),
        )