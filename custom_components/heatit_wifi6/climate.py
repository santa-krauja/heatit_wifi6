import logging

from homeassistant.components.climate import ClimateEntity
from homeassistant.components.climate.const import ClimateEntityFeature, HVACMode, HVACAction
from homeassistant.components.persistent_notification import async_create as pn_async_create
from homeassistant.const import UnitOfTemperature
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, SENSORMODES, SENSORVALUES

_LOGGER = logging.getLogger(__name__)

PARAM_HEATING_NAME = "heatingSetpoint"
PARAM_COOLING_NAME = "coolingSetpoint"


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([HeatitWiFi6Thermostat(coordinator)])


class HeatitWiFi6Thermostat(CoordinatorEntity, ClimateEntity):

    def __init__(self, coordinator):
        super().__init__(coordinator)

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self.coordinator.device_id)},
            name=self.coordinator.device_name,
            manufacturer="Heatit Controls",
            model="WiFi6 Thermostat",
        )

    @property
    def unique_id(self):
        return f"heatit_wifi6_{self.coordinator.device_id}"

    @property
    def name(self):
        return self.coordinator.device_name

    @property
    def icon(self):
        if self.hvac_mode == HVACMode.HEAT:
            return "mdi:radiator"
        return "mdi:radiator-off"

    @property
    def temperature_unit(self):
        return UnitOfTemperature.CELSIUS

    @property
    def current_temperature(self):
        data = self.coordinator.data
        match data.get("parameters", {}).get("sensorMode"):
            case 0:     return data.get("floorTemperature")
            case 3 | 4: return data.get("externalTemperature")
            case _:     return data.get("internalTemperature")

    @property
    def target_temperature(self):
        data = self.coordinator.data
        match data.get("parameters", {}).get("operatingMode"):
            case 1: return data.get("parameters", {}).get("heatingSetpoint")
            case 2: return data.get("parameters", {}).get("coolingSetpoint")
            case 3: return data.get("parameters", {}).get("ecoSetpoint")
            case _: return None

    @property
    def hvac_mode(self):
        operating_mode = self.coordinator.data.get("parameters", {}).get("operatingMode")
        return self._heatit_operatingmode_to_hvac_mode(operating_mode)

    @property
    def hvac_modes(self):
        match self.hvac_mode:
            case HVACMode.HEAT: return [HVACMode.OFF, HVACMode.HEAT]
            case HVACMode.COOL: return [HVACMode.OFF, HVACMode.COOL]
            case _: return [HVACMode.OFF, HVACMode.HEAT]

    @property
    def hvac_action(self):
        return self._heatit_state_to_hvac_action(self.coordinator.data.get("state"))

    @property
    def supported_features(self):
        return ClimateEntityFeature.TURN_OFF | ClimateEntityFeature.TURN_ON | ClimateEntityFeature.TARGET_TEMPERATURE

    @property
    def extra_state_attributes(self):
        data = self.coordinator.data
        params = data.get("parameters", {})
        owd = params.get("OWD", {})
        net = data.get("network", {})
        return {
            "param_sensorMode": SENSORMODES.get(params.get("sensorMode"), "Unknown"),
            "param_sensorValue": SENSORVALUES.get(params.get("sensorValue"), "Unknown"),
            "param_internalMinimumTemperatureLimit": params.get("internalMinimumTemperatureLimit"),
            "param_internalMaximumTemperatureLimit": params.get("internalMaximumTemperatureLimit"),
            "param_floorMinimumTemperatureLimit": params.get("floorMinimumTemperatureLimit"),
            "param_floorMaximumTemperatureLimit": params.get("floorMaximumTemperatureLimit"),
            "param_externalMinimumTemperatureLimit": params.get("externalMinimumTemperatureLimit"),
            "param_externalMaximumTemperatureLimit": params.get("externalMaximumTemperatureLimit"),
            "param_internalCalibration": params.get("internalCalibration"),
            "param_floorCalibration": params.get("floorCalibration"),
            "param_externalCalibration": params.get("externalCalibration"),
            "param_regulationMode": params.get("regulationMode"),
            "param_temperatureControlHysteresis": params.get("temperatureControlHysteresis"),
            "param_temperatureDisplay": params.get("temperatureDisplay"),
            "param_activeDisplayBrightness": params.get("activeDisplayBrightness"),
            "param_standbyDisplayBrightness": params.get("standbyDisplayBrightness"),
            "param_actionAfterError": params.get("actionAfterError"),
            "param_powerRegulatorActiveTime": params.get("powerRegulatorActiveTime"),
            "param_sizeOfLoad": params.get("sizeOfLoad"),
            "param_disableButtons": params.get("disableButtons"),
            "owd_openWindowDetection": owd.get("openWindowDetection"),
            "owd_activeNow": owd.get("activeNow"),
            "net_ssid": net.get("SSID"),
            "net_mac": net.get("mac"),
            "net_ipAddress": net.get("ipAddress"),
            "net_wifiSignalStrength": net.get("wifiSignalStrength"),
            "net_status": net.get("status"),
            "hw_firmware": data.get("firmware"),
        }

    async def async_set_temperature(self, **kwargs):
        if self.hvac_mode == HVACMode.OFF:
            _LOGGER.info("async_set_temperature(): Device %s is off. Target temperature can only be changed when on.", self.coordinator.device_name)
            pn_async_create(
                self.hass,
                "Target temperature can be changed only when Heatit WiFi6 device is ON.",
                title="Heatit WiFi6 Thermostat",
            )
            return
        temperature = kwargs.get("temperature")
        if temperature is None:
            _LOGGER.error("async_set_temperature(): No temperature value provided.")
            return
        operating_mode = self.coordinator.data.get("parameters", {}).get("operatingMode")
        match operating_mode:
            case 1: param = "heatingSetpoint"
            case 2: param = "coolingSetpoint"
            case 3: param = "ecoSetpoint"
            case _: return
        if await self.coordinator.api.set_parameter(param, temperature):
            await self.coordinator.async_request_refresh()

    async def async_set_hvac_mode(self, hvac_mode, force=False):
        if not force and hvac_mode not in self.hvac_modes:
            _LOGGER.error("async_set_hvac_mode(): unsupported HVACMode: %s", str(hvac_mode))
            return
        operating_mode = self._hvac_mode_to_heatit_operatingmode(hvac_mode)
        if await self.coordinator.api.set_parameter("operatingMode", operating_mode):
            await self.coordinator.async_request_refresh()

    async def async_set_preset_mode(self, preset_mode):
        _LOGGER.warning("async_set_preset_mode(): Preset modes not implemented. (%s)", str(preset_mode))

    def _hvac_mode_to_heatit_operatingmode(self, mode):
        match mode:
            case HVACMode.OFF:  return 0
            case HVACMode.HEAT: return 1
            case HVACMode.COOL: return 2
            case _:
                _LOGGER.error("_hvac_mode_to_heatit_operatingmode(): Unsupported mode: %s", str(mode))
                return -1

    def _heatit_operatingmode_to_hvac_mode(self, operatingmode):
        match operatingmode:
            case 0: return HVACMode.OFF
            case 1: return HVACMode.HEAT
            case 2: return HVACMode.COOL
            case 3: return HVACMode.HEAT  # Eco works like heating
            case _:
                _LOGGER.error("_heatit_operatingmode_to_hvac_mode(): Unknown operating mode: %s", str(operatingmode))
                return None

    def _heatit_state_to_hvac_action(self, state):
        match state:
            case "Idle":    return HVACAction.OFF if self.hvac_mode == HVACMode.OFF else HVACAction.IDLE
            case "Heating": return HVACAction.HEATING
            case "Cooling": return HVACAction.COOLING
            case _:
                _LOGGER.error("_heatit_state_to_hvac_action(): Unknown state: %s", str(state))
                return None
