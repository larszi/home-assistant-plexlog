# v2.2.0

- Added energy (kWh) sensors (`device_class: energy`, `state_class: total_increasing`) so Plexlog data can be selected in the Energy dashboard: Solar Energy Register One/Two, Grid Import/Export Energy, Battery Charge/Discharge Energy and Home Consumption Energy. Totals are integrated from the power values and restored after restarts.
- Fixed a `KeyError` on Network Usage / Battery Usage when the first Modbus refresh fails; coordinator data is now per instance.
- Energy sensors ignore implausible power samples (above 30 kW, e.g. register overflow) so bad reads don't create fake import/export energy.
- Added unit tests for the energy integration.

- All sensors now set `state_class: measurement`, so Home Assistant keeps long-term statistics and the sensors can be selected in the Energy dashboard.
- Battery State sensor now uses `device_class: battery` instead of `power`.
- Sensors now report through `native_value` / `native_unit_of_measurement`.
- Fixed an `UnboundLocalError` when a Modbus read hit a broken pipe. The client now reconnects and retries once, and returns no value if the read still fails or the device returns an error response.
- README: documented how to use the sensors in the Energy dashboard.

# v2.0.0

- Implemented a coordinator for Modbus requests, allowing all sensors to fetch data simultaneously. This ensures that values are synchronized and eliminates potential time mismatches, which could previously be up to 19 seconds.
