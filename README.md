# TFA.me for Home Assistant

[English](README.md) | [Deutsch](README.de.md)

![TFA.me](custom_components/tfa_me/brand/logo.png)

Local integration of TFA.me Wi-Fi weather stations and wireless sensors from TFA Dostmann. Measurement data is polled directly from the station on your local network every minute. No cloud account is required by the integration.

## Features

- Automatic creation of station and wireless sensor devices as measurements arrive.
- Temperature, humidity, pressure, CO₂, rain and wind measurements, depending on the device.
- Battery status and radio signal strength (RSSI).
- Setup using the station's IP address or serial number.
- English and German translations.

## Installation

[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=DrMatthiasBlaschke&repository=https%3A%2F%2Fgithub.com%2FDrMatthiasBlaschke%2Ftfa_me&category=Integration)

Requires Home Assistant 2026.12.0 or later (minimum target; older releases have not been verified).

1. Enable **Local API** on your station as described in the [user guide](docs/guide.md#station-basic-configuration-steps).
2. Open **Settings > Marketplace** in Home Assistant and add this repository from its link: https://github.com/DrMatthiasBlaschke/tfa_me. Connect your GitHub account if requested.
3. Install TFA.me and restart Home Assistant if requested.
4. Open **Settings > Devices & services > Add integration**, select **TFA.me station** and enter its IP address or station ID.

[![Set up TFA.me](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=tfa_me)

For manual testing, copy `custom_components/tfa_me` into the `custom_components` directory of your Home Assistant configuration and restart.

## Documentation

[Complete user guide](docs/guide.md): supported models, station configuration, measurement units, entity names, icons and troubleshooting.

![Local API settings](docs/images/tfa_me_local_api_activation.png)

## Support

Report issues using the [issue tracker](https://github.com/DrMatthiasBlaschke/tfa_me/issues). Include your Home Assistant version, integration version, station type and firmware version. Remove sensitive network information from logs.

## Development

See [development notes](docs/development.md). The integration uses `tfa-me-ha-local==1.0.11` from PyPI.
