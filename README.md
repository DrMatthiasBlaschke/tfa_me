# TFA.me for Home Assistant

[English](README.md) | [Deutsch](README.de.md)

![TFA.me](custom_components/tfa_me/brand/logo.png)

Local integration of TFA.me Wi-Fi weather stations and wireless sensors from TFA Dostmann. Measurement data is polled directly from the station on your local network every minute. No cloud account is required by the integration.

## Features

- Automatic creation of station and wireless sensor devices as measurements arrive.
- Temperature, humidity, pressure, CO₂, rain and wind measurements, depending on the device.
- Automatic station discovery via Zeroconf (mDNS).
- A7 water sensor with wet/dry water contact.
- Battery status and radio signal strength (RSSI).
- Setup using the station's IP address or serial number.
- English and German translations.

## Installation

[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=DrMatthiasBlaschke&repository=tfa_me&category=integration)

Requires Home Assistant 2026.12.0 or later (minimum target; older releases have not been verified).

1. Enable **Local API** on your station as described in the [user guide](docs/guide.md#station-basic-configuration-steps).
2. Open **Settings > Marketplace** in Home Assistant and search for **TFA.me**, or use the button above. No GitHub account or manual repository addition is required for catalog installation.
3. Install TFA.me and restart Home Assistant if requested.
4. Open **Settings > Devices & services** and add the discovered TFA.me station. Keep either the IP address or the station ID in the prefilled field and delete the other value (including `or`). Alternatively, use **Add integration**, select **TFA.me station** and enter its IP address or station ID.

[![Set up TFA.me](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=tfa_me)

### Alternative installation

If the Marketplace button does not work, open **Settings > Marketplace** in Home Assistant, search for **TFA.me** and install the integration. No GitHub account is required for catalog installation.

If TFA.me cannot be found in the catalog, you can alternatively add the following GitHub repository manually as a custom repository (category **Integration**):

```text
https://github.com/DrMatthiasBlaschke/tfa_me
```

Adding a custom repository may require a GitHub account. Install TFA.me, restart Home Assistant if requested and continue with the station setup described above.

### Updates

For updates, use **Settings > Updates** and restart Home Assistant after installation.

For manual testing, copy `custom_components/tfa_me` into the `custom_components` directory of your Home Assistant configuration and restart.

## Documentation

[Complete user guide](docs/guide.md): supported models, station configuration, measurement units, entity names, icons and troubleshooting.

![Local API settings](docs/images/tfa_me_local_api_activation.png)

## Support

Report issues using the [issue tracker](https://github.com/DrMatthiasBlaschke/tfa_me/issues). Include your Home Assistant version, integration version, station type and firmware version. Remove sensitive network information from logs.

## Development

See [development notes](docs/development.md). The integration uses `tfa-me-ha-local==1.0.12` from PyPI.
