#  Home Assistant Plexlog Integration

[![hacs_badge](https://img.shields.io/badge/hacs-Default-41BDF5.svg)](https://hacs.xyz)
[![GitHub](https://img.shields.io/github/license/larszi/home-assistant-plexlog?color=green)](https://github.com/larszi/home-assistant-plexlog/blob/main/LICENSE)
[![GitHub release (latest by date)](https://img.shields.io/github/v/release/larszi/home-assistant-plexlog?color=green)](https://github.com/larszi/home-assistant-plexlog/releases/latest)

---
This integration allows Home Assistant to interface with [Plexlogs Devices](https://plexlog.de/), enabling local network readout of Plexlogs data 🎉. 

## Installation via HACS

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=larszi&repository=home-assistant-plexlog&category=integration)
Or manually add the integration repository to HACS.


## Sensors Provided
- **Battery Level** 🔋
- **Battery Usage** 📉
- **Current Power Usage** ⚡
- **Current Solar Power Register One** 🌞
- **Current Solar Power Register Two** 🌞
- **Network Usage** 🌐
  
![HA Image](./assets/ha-overview.png)



## Features
- **UI Configuration**: Easily configure the integration through the Home Assistant UI.
- **Changing Icons**: Depending on the state of the sensor, the icon will change accordingly.
- **Long-term statistics**: All sensors report `state_class: measurement`, so Home Assistant keeps long-term statistics for them.

## Energy Dashboard
The integration provides **power** sensors (W) and a **battery state of charge** sensor (%), which the [Energy dashboard](https://www.home-assistant.io/docs/energy/) accepts directly:

| Sensor | `device_class` | `state_class` | Unit |
|---|---|---|---|
| Power sensors | `power` | `measurement` | W |
| Battery State | `battery` | `measurement` | % |

Where to use each sensor:

| Energy dashboard field | Plexlog sensor |
|---|---|
| Electricity grid → Power measurement | Network Usage |
| Solar panels → Solar production power | Solar Power Register One / Two |
| Home battery storage → Power measurement | Battery Usage |
| Home battery storage → State of charge | Battery State |
| Home consumption / Individual devices → Power | Current Power Usage Register One / Two |

The integration does not provide energy (kWh) sensors. To set up the dashboard:

1. Go to **Settings** > **Dashboards** > **Energy**.
2. Add a source (solar panels, grid or home battery) and select the matching Plexlog power sensor.
3. Select **Save**. Home Assistant suggests an [Integration (Riemann sum integral)](https://www.home-assistant.io/integrations/integration/) helper that calculates kWh from the power sensor. Select **Create**.

For **grid** and **home battery** sources, set **Type of power measurement**. Home Assistant expects grid import and battery discharge to be positive. If the flows show the wrong direction, select **Inverted**. See [Power measurement sign conventions](https://www.home-assistant.io/docs/energy/faq/#power-measurement-sign-conventions).

The kWh helpers start counting when they are created, so earlier values are not included.

If a sensor does not show up in the selection list, see the [Energy FAQ troubleshooting section](https://www.home-assistant.io/docs/energy/faq/#symptom-the-sensor-doesnt-appear-in-the-selection-list).


## Technical Details

### Modbus
The integration uses the Modbus protocol to communicate with the Plexlogs devices. It is using the following Modbus registers:

**Salve ID: 1**
**TCP Port: 503 (Can be changed)**

- **Current Solar Power Register One**: 0x0 Signed Integer 32
- **Current Solar Power Register Two**: 0x1 Signed Integer 32
- **Current Power Usage**: 0x2 Signed Integer 32
- **Current Power Usage**: 0x3 Signed Integer 32
- **Battery Level**: 0x36 Unsigned Integer 16
- **Battery Usage**: 0x37 Signed Integer 32
- **Battery Usage**: 0x38 Signed Integer 32

#### Finding the IP Address of the Plexlogs Device
You can also find the IP address of the Plexlogs device by our router, otherwise, for Linux users, you can use the following command:

`nmap -p 503 X.X.X.0/24 | grep "open" -C 10` 

This scan your network for devices with port 503 open.


## Note:
 This integration is in no way or form affiliated with Plexlogs. This is a third-party integration that uses the Modbus protocol to communicate with the Plexlogs devices. Therefore, there is no guarantee that this integration will work with all Plexlogs devices. If you encounter any issues, please open an issue on the GitHub repository. You also take full responsibility for any issues that may arise from using this integration.


