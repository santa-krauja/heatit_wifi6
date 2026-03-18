import logging

from homeassistant.components.sensor import SensorEntity, SensorDeviceClass, SensorStateClass
from homeassistant.const import EntityCategory, UnitOfTemperature, UnitOfPower, UnitOfEnergy
from homeassistant.core import callback
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        HeatitInternalTempSensor(coordinator),
        HeatitFloorTempSensor(coordinator),
        HeatitExternalTempSensor(coordinator),
        HeatitHeatingSetpointSensor(coordinator),
        HeatitCoolingSetpointSensor(coordinator),
        HeatitEcoSetpointSensor(coordinator),
        HeatitPowerSensor(coordinator),
        HeatitEnergySensor(coordinator),
        HeatitDailyEnergySensor(coordinator),
    ])


class HeatitSensorBase(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self.coordinator.device_id)},
            name=self.coordinator.device_name,
            manufacturer="Heatit Controls",
            model="WiFi6 Thermostat",
        )


class HeatitInternalTempSensor(HeatitSensorBase):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS

    @property
    def unique_id(self):
        return f"heatit_wifi6_{self.coordinator.device_id}_internal_temp"

    @property
    def name(self):
        return "Internal Temperature"

    @property
    def native_value(self):
        return self.coordinator.data.get("internalTemperature")


class HeatitFloorTempSensor(HeatitSensorBase):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS

    @property
    def unique_id(self):
        return f"heatit_wifi6_{self.coordinator.device_id}_floor_temp"

    @property
    def name(self):
        return "Floor Temperature"

    @property
    def native_value(self):
        return self.coordinator.data.get("floorTemperature")


class HeatitExternalTempSensor(HeatitSensorBase):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def unique_id(self):
        return f"heatit_wifi6_{self.coordinator.device_id}_external_temp"

    @property
    def name(self):
        return "External Temperature"

    @property
    def native_value(self):
        return self.coordinator.data.get("externalTemperature")


class HeatitHeatingSetpointSensor(HeatitSensorBase):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def unique_id(self):
        return f"heatit_wifi6_{self.coordinator.device_id}_heating_setpoint"

    @property
    def name(self):
        return "Heating Setpoint"

    @property
    def native_value(self):
        return self.coordinator.data.get("parameters", {}).get("heatingSetpoint")


class HeatitCoolingSetpointSensor(HeatitSensorBase):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def unique_id(self):
        return f"heatit_wifi6_{self.coordinator.device_id}_cooling_setpoint"

    @property
    def name(self):
        return "Cooling Setpoint"

    @property
    def native_value(self):
        return self.coordinator.data.get("parameters", {}).get("coolingSetpoint")


class HeatitEcoSetpointSensor(HeatitSensorBase):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def unique_id(self):
        return f"heatit_wifi6_{self.coordinator.device_id}_eco_setpoint"

    @property
    def name(self):
        return "Eco Setpoint"

    @property
    def native_value(self):
        return self.coordinator.data.get("parameters", {}).get("ecoSetpoint")


class HeatitPowerSensor(HeatitSensorBase):
    _attr_device_class = SensorDeviceClass.POWER
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfPower.WATT

    @property
    def unique_id(self):
        return f"heatit_wifi6_{self.coordinator.device_id}_current_power"

    @property
    def name(self):
        return "Current Power"

    @property
    def native_value(self):
        return self.coordinator.data.get("currentPower")


class HeatitEnergySensor(HeatitSensorBase):
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def unique_id(self):
        return f"heatit_wifi6_{self.coordinator.device_id}_total_consumption"

    @property
    def name(self):
        return "Total Consumption"

    @property
    def native_value(self):
        return self.coordinator.data.get("totalConsumption")


class HeatitDailyEnergySensor(HeatitSensorBase, RestoreEntity):
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR

    def __init__(self, coordinator):
        super().__init__(coordinator)
        self._start_of_day_total = None
        self._last_reset = None
        self._unsub_midnight = None

    async def async_added_to_hass(self):
        await super().async_added_to_hass()

        last_state = await self.async_get_last_state()
        if last_state and last_state.attributes.get("start_of_day_total") is not None:
            try:
                self._start_of_day_total = float(last_state.attributes["start_of_day_total"])
                if last_state.attributes.get("last_reset"):
                    self._last_reset = dt_util.parse_datetime(last_state.attributes["last_reset"])
            except (ValueError, TypeError):
                pass

        if self._start_of_day_total is None and self.coordinator.data:
            self._start_of_day_total = self.coordinator.data.get("totalConsumption")

        if self._last_reset is None:
            now = dt_util.now()
            self._last_reset = now.replace(hour=0, minute=0, second=0, microsecond=0)

        self._unsub_midnight = async_track_time_change(
            self.hass, self._midnight_reset, hour=0, minute=0, second=0
        )

    async def async_will_remove_from_hass(self):
        if self._unsub_midnight:
            self._unsub_midnight()

    @callback
    def _midnight_reset(self, now):
        current_total = self.coordinator.data.get("totalConsumption") if self.coordinator.data else None
        if current_total is not None:
            self._start_of_day_total = current_total
            self._last_reset = now
            self.async_write_ha_state()

    @property
    def unique_id(self):
        return f"heatit_wifi6_{self.coordinator.device_id}_daily_consumption"

    @property
    def name(self):
        return "Daily Consumption"

    @property
    def last_reset(self):
        return self._last_reset

    @property
    def native_value(self):
        current_total = self.coordinator.data.get("totalConsumption") if self.coordinator.data else None
        if current_total is None or self._start_of_day_total is None:
            return None
        return round(max(0.0, current_total - self._start_of_day_total), 3)

    @property
    def extra_state_attributes(self):
        return {
            "start_of_day_total": self._start_of_day_total,
            "last_reset": self._last_reset.isoformat() if self._last_reset else None,
        }
