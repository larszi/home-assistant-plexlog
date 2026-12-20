from asyncio import sleep
import asyncio
from datetime import timedelta
import logging
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
    UpdateFailed,
)
from pymodbus.client import ModbusTcpClient
from homeassistant.const import CONF_PORT, CONF_IP_ADDRESS

_LOGGER = logging.getLogger(__name__)
SCAN_INTERVAL = timedelta(seconds=20)

class ModbusCoordinator(DataUpdateCoordinator):
    """Modbus coordinator."""
    # Registers to read from the modbus device
    registers_to_read = [0, 1, 2, 3, 36, 37, 38]

    def __init__(self, hass, config):
        """Initialize coordinator."""
        # Per-instance data; derived registers 100/101 default to None so
        # sensors don't raise KeyError if the first refresh fails.
        self._data: dict[int, int | None] = {100: None, 101: None}

        self.ip_address = config.data[CONF_IP_ADDRESS]
        self.port = config.data[CONF_PORT]
        _LOGGER.info("Creating coordinator with ip %s and port %s", self.ip_address, self.port)

        super().__init__(
            hass,
            _LOGGER,
            name="Plexlogger Modbus Coordinator",
            update_interval=timedelta(seconds=20),
            always_update=True
        )
        modbusClient = ModbusTcpClient(host=self.ip_address, port=self.port)
        modbusClient.connect()

        self._modbusClient = modbusClient

    

    async def _async_setup(self):
        """Set up the coordinator

        This is the place to set up your coordinator,
        or to load data, that only needs to be loaded once.

        This method will be called automatically during
        coordinator.async_config_entry_first_refresh.
        """
        _LOGGER.debug("Updating _async_setup ModbusCoordinator")
        try:
            if not self._modbusClient.connected:
                _LOGGER.error("Modbus client is not connected")
            
        except Exception as e:
            _LOGGER.error("An error occurred while _async_setup: %s", e)


    async def _async_update_data(self):
        # TODO: this need a bit of clean up
        """Fetch data from API endpoint."""
        _LOGGER.debug("Updating _async_update_data ModbusCoordinator")
        try:
            # Try to read old power usage, this will fail if it's the first time we read data
            old_power_usage = self._data.get(3) or 0

            # Read all registers from modbus device
            for register in self.registers_to_read:
                self._data[register] = await self.read_one_input_register(register)

            # Calculate power usage
            current_solar_power = self._data[1]
            current_power_usage = self._data[3]
            current_battery_power_one = self._data[37]
            current_battery_power_two = self._data[38]
            if None in (
                current_solar_power,
                current_power_usage,
                current_battery_power_one,
                current_battery_power_two,
            ):
                _LOGGER.error("Incomplete Modbus read, skipping derived values")
                self._data[100] = None
                self._data[101] = None
                return
            battery_usage = 0

             # Handle bad data by current_power_usage being too high
            if current_power_usage > old_power_usage + 25000:
                # We have bad data, use the old value
                current_power_usage = old_power_usage
                self._data[3] = old_power_usage

            # If batt_reg_one is 0, then the battery discharging, amount will be in reg_two
            if current_battery_power_one == 0:
                battery_usage = -current_battery_power_two
            # If batt_reg_one is != 0, then the battery charging, amount will be the difference between reg_one and reg_two
            else:
                battery_usage = current_battery_power_one - current_battery_power_two

            power_usage = current_power_usage - current_solar_power  - abs(battery_usage)
            self._data[100] = power_usage
            self._data[101] = -battery_usage

            _LOGGER.debug("Update from Modbus currentPowerUsage: %s", power_usage)
            _LOGGER.debug("Update from Modbus batteryUsage: %s", battery_usage)
            _LOGGER.debug("Update from Modbus solarPower: %s", current_solar_power)

        except Exception as e:
            _LOGGER.error("An error occurred e: %s", e)


    def getRegisterValue(self, register):
        """Fetch data from internal data dict."""
        return self._data.get(register)
    

    async def read_one_input_register(self, register):
        """Read one input register.

        Returns the register value, or None if it could not be read. On a
        broken pipe the client is reconnected and the read is retried once.
        """
        registerValue = None
        try:
            registerValue = self._read_register(register)
        except BrokenPipeError:
            _LOGGER.error("Broken pipe error will try to reconnect")
            self._modbusClient.close()
            self._modbusClient.connect()
            _LOGGER.error("Reconnected to modbus")
            try:
                registerValue = self._read_register(register)
            except BrokenPipeError:
                _LOGGER.error("Broken pipe error again after reconnect")
        # Sleep to avoid modbus error
        await asyncio.sleep(0.02)
        if registerValue is not None:
            return registerValue
        else:
            _LOGGER.error("Failed to read register at %s", register)
            return None

    def _read_register(self, register):
        """Read a single input register, returning None on a Modbus error response."""
        response = self._modbusClient.read_input_registers(register, count=1)
        if response.isError() or not response.registers:
            return None
        return response.registers[0]
