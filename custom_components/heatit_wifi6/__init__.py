import logging
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.typing import ConfigType
from homeassistant.const import CONF_HOST, CONF_NAME
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.exceptions import ConfigEntryNotReady

from .api import HeatitWiFi6API
from .const import DOMAIN, POLL_INTERVAL

_LOGGER = logging.getLogger(__name__)

PLATFORMS = ["climate", "sensor"]


class HeatitWiFi6Coordinator(DataUpdateCoordinator):
    def __init__(self, hass: HomeAssistant, api: HeatitWiFi6API, name: str):
        super().__init__(
            hass,
            _LOGGER,
            name=f"Heatit WiFi6 ({name})",
            update_interval=timedelta(minutes=POLL_INTERVAL),
        )
        self.api = api
        self.device_name = name

    @property
    def device_id(self) -> str:
        return self.data.get("id", "unknown") if self.data else "unknown"

    async def _async_update_data(self):
        data = await self.api.get_status()
        if not data:
            raise UpdateFailed("Empty response from Heatit WiFi6 API")
        return data


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    hass.data.setdefault(DOMAIN, {})
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hass.data.setdefault(DOMAIN, {})

    name = entry.data[CONF_NAME]
    host = entry.data[CONF_HOST]
    _LOGGER.info("Heatit async_setup_entry() called for: %s (%s)", name, host)

    api = HeatitWiFi6API(host)
    coordinator = HeatitWiFi6Coordinator(hass, api, name)
    await coordinator.async_config_entry_first_refresh()  # raises ConfigEntryNotReady on failure

    hass.data[DOMAIN][entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    _LOGGER.info("async_unload_entry() called for host: %s", str(entry.data[CONF_HOST]))
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok
