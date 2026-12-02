# TFA.me für Home Assistant

[English](README.md) | [Deutsch](README.de.md)

![TFA.me](custom_components/tfa_me/brand/logo.png)

Lokale Integration der TFA.me-WLAN-Wetterstationen und Funksensoren von TFA Dostmann. Die Messdaten werden jede Minute direkt von der Station im lokalen Netzwerk abgefragt. Für die Integration ist kein Cloud-Konto erforderlich.

## Funktionen

- Automatisches Anlegen der Station und der Funksensoren als Geräte, sobald Messwerte vorliegen.
- Temperatur, Luftfeuchtigkeit, Luftdruck, CO₂, Regen- und Windmesswerte, abhängig vom Gerät.
- Batteriestatus und Funksignalstärke (RSSI).
- Einrichtung über die IP-Adresse oder Seriennummer der Station.
- Englische und deutsche Übersetzungen.

## Installation

[![TFA.me im Marketplace öffnen](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=DrMatthiasBlaschke&repository=https%3A%2F%2Fgithub.com%2FDrMatthiasBlaschke%2Ftfa_me&category=Integration)

Erfordert Home Assistant 2026.12.0 oder neuer (vorgesehene Mindestversion; ältere Versionen wurden nicht überprüft).

1. Aktiviere die **Local API** deiner Station wie in der [Bedienungsanleitung (Englisch)](docs/guide.md#station-basic-configuration-steps) beschrieben.
2. Öffne **Einstellungen > Marketplace** in Home Assistant und füge dieses Repository über seinen Link hinzu: https://github.com/DrMatthiasBlaschke/tfa_me. Verbinde dein GitHub-Konto, falls du dazu aufgefordert wirst.
3. Installiere TFA.me und starte Home Assistant neu, falls erforderlich.
4. Öffne **Einstellungen > Geräte & Dienste > Integration hinzufügen**, wähle **TFA.me station** und gib die IP-Adresse oder Stations-ID ein.

[![TFA.me einrichten](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=tfa_me)

Für manuelle Tests kopiere `custom_components/tfa_me` in das Verzeichnis `custom_components` deiner Home-Assistant-Konfiguration und starte Home Assistant neu.

## Dokumentation

[Vollständige Bedienungsanleitung (Englisch)](docs/guide.md): unterstützte Modelle, Stationskonfiguration, Maßeinheiten, Entitätsnamen, Symbole und Fehlerbehebung.

![Local-API-Einstellungen](docs/images/tfa_me_local_api_activation.png)

## Support

Melde Fehler über den [Issue-Tracker](https://github.com/DrMatthiasBlaschke/tfa_me/issues). Gib deine Home-Assistant-Version, Integrationsversion, den Stationstyp und die Firmware-Version an. Entferne vertrauliche Netzwerkinformationen aus den Protokollen.

## Entwicklung

Siehe [Entwicklungshinweise (Englisch)](docs/development.md). Die Integration verwendet `tfa-me-ha-local==1.0.11` von PyPI.
