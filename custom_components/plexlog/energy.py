"""Energy (kWh) sensors derived from the Plexlog power registers."""
from __future__ import annotations

import logging
import time

from homeassistant.components.sensor import (
    RestoreSensor,
    SensorDeviceClass,
    SensorStateClass,
)
from homeassistant.const import UnitOfEnergy
from homeassistant.core import callback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .integrator import EnergyIntegrator, split

_LOGGER = logging.getLogger(__name__)


class PlexlogEnergySensor(CoordinatorEntity, RestoreSensor):
    """kWh total integrated from one coordinator power register."""

    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_suggested_display_precision = 3

    def __init__(self, coordinator, entry, *, key, name, register, part, icon):
        super().__init__(coordinator)
        self._entry = entry
        self._register = register
        self._part = part
        self._attr_name = name
        self._attr_unique_id = f"{DOMAIN}-{key}"
        self._attr_icon = icon
        self._integrator = EnergyIntegrator()

    @property
    def device_info(self):
        return {"identifiers": {(DOMAIN, self._entry.runtime_data._ip_address)}}

    @property
    def native_value(self):
        return round(self._integrator.total_kwh, 6)

    async def async_added_to_hass(self) -> None:
        """Restore the previous total after a restart."""
        await super().async_added_to_hass()
        last = await self.async_get_last_sensor_data()
        if last is not None and last.native_value is not None:
            try:
                self._integrator.total_kwh = float(last.native_value)
            except (TypeError, ValueError):
                _LOGGER.warning("Could not restore state for %s", self.entity_id)

    @callback
    def _handle_coordinator_update(self) -> None:
        try:
            raw = self.coordinator.getRegisterValue(self._register)
        except KeyError:
            raw = None
        self._integrator.update(split(raw, self._part), time.monotonic())
        self.async_write_ha_state()
