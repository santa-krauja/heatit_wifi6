import logging

from homeassistant.components.sensor import SensorEntity, SensorDeviceClass, SensorStateClass
from homeassistant.const import UnitOfTemperature, UnitOfPower, UnitOfEnergy
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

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
    ])


class HeatitSensorBase(CoordinatorEntity, SensorEntity):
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
        return f"{self.coordinator.device_name} Internal Temperature"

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
        return f"{self.coordinator.device_name} Floor Temperature"

    @property
    def native_value(self):
        return self.coordinator.data.get("floorTemperature")


class HeatitExternalTempSensor(HeatitSensorBase):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS

    @property
    def unique_id(self):
        return f"heatit_wifi6_{self.coordinator.device_id}_external_temp"

    @property
    def name(self):
        return f"{self.coordinator.device_name} External Temperature"

    @property
    def native_value(self):
        return self.coordinator.data.get("externalTemperature")


class HeatitHeatingSetpointSensor(HeatitSensorBase):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS

    @property
    def unique_id(self):
        return f"heatit_wifi6_{self.coordinator.device_id}_heating_setpoint"

    @property
    def name(self):
        return f"{self.coordinator.device_name} Heating Setpoint"

    @property
    def native_value(self):
        return self.coordinator.data.get("parameters", {}).get("heatingSetpoint")


class HeatitCoolingSetpointSensor(HeatitSensorBase):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS

    @property
    def unique_id(self):
        return f"heatit_wifi6_{self.coordinator.device_id}_cooling_setpoint"

    @property
    def name(self):
        return f"{self.coordinator.device_name} Cooling Setpoint"

    @property
    def native_value(self):
        return self.coordinator.data.get("parameters", {}).get("coolingSetpoint")


class HeatitEcoSetpointSensor(HeatitSensorBase):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS

    @property
    def unique_id(self):
        return f"heatit_wifi6_{self.coordinator.device_id}_eco_setpoint"

    @property
    def name(self):
        return f"{self.coordinator.device_name} Eco Setpoint"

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
        return f"{self.coordinator.device_name} Current Power"

    @property
    def native_value(self):
        return self.coordinator.data.get("currentPower")


class HeatitEnergySensor(HeatitSensorBase):
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR

    @property
    def unique_id(self):
        return f"heatit_wifi6_{self.coordinator.device_id}_total_consumption"

    @property
    def name(self):
        return f"{self.coordinator.device_name} Total Consumption"

    @property
    def native_value(self):
        return self.coordinator.data.get("totalConsumption")
