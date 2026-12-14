# TFA.me für Home Assistant

[English](README.md) | [Deutsch](README.de.md)

![TFA.me](custom_components/tfa_me/brand/logo.png)

Lokale Integration der TFA.me-WLAN-Wetterstationen und Funksensoren von TFA Dostmann. Die Messdaten werden jede Minute direkt von der Station im lokalen Netzwerk abgefragt. Für die Integration ist kein Cloud-Konto erforderlich.

## Funktionen

- Automatisches Anlegen der Station und der Funksensoren als Geräte, sobald Messwerte vorliegen.
- Temperatur, Luftfeuchtigkeit, Luftdruck, CO₂, Regen- und Windmesswerte, abhängig vom Gerät.
- Automatische Stationserkennung über Zeroconf (mDNS).
- A7-Wassermelder mit Wasserkontakt (trocken/nass).
- Batteriestatus und Funksignalstärke (RSSI).
- Einrichtung über die IP-Adresse oder Seriennummer der Station.
- Englische und deutsche Übersetzungen.

## Installation

[![TFA.me im Marketplace öffnen](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=DrMatthiasBlaschke&repository=tfa_me&category=integration)

Erfordert Home Assistant 2026.12.0 oder neuer (vorgesehene Mindestversion; ältere Versionen wurden nicht überprüft).

1. Aktiviere die **Local API** deiner Station wie in der [Bedienungsanleitung](docs/guide.de.md#station-grundkonfiguration) beschrieben.
2. Öffne **Einstellungen > Marketplace** in Home Assistant und suche nach **TFA.me** oder nutze die Schaltfläche oben. Für die Installation aus dem Katalog sind weder ein GitHub-Konto noch das manuelle Hinzufügen des Repositorys erforderlich.
3. Installiere TFA.me und starte Home Assistant neu, falls erforderlich.
4. Öffne **Einstellungen > Geräte & Dienste** und füge die erkannte TFA.me-Station hinzu. Behalte im vorausgefüllten Feld entweder die IP-Adresse oder die Stations-ID und lösche den anderen Wert einschließlich `or`. Alternativ wähle **Integration hinzufügen**, dann **TFA.me station**, und gib die IP-Adresse oder Stations-ID ein.

[![TFA.me einrichten](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=tfa_me)

### Alternative Installation

Falls der Marketplace-Button nicht funktioniert, öffne **Einstellungen > Marketplace** in Home Assistant, suche nach **TFA.me** und installiere die Integration. Für die Installation aus dem Katalog ist kein GitHub-Konto erforderlich.

Falls TFA.me nicht im Katalog gefunden wird, kannst du alternativ das folgende GitHub-Repository manuell als benutzerdefiniertes Repository hinzufügen (Kategorie **Integration**):

```text
https://github.com/DrMatthiasBlaschke/tfa_me
```

Für das manuelle Hinzufügen eines Repositorys kann ein GitHub-Konto erforderlich sein. Installiere TFA.me, starte Home Assistant bei Bedarf neu und fahre mit der oben beschriebenen Einrichtung der Station fort.

### Updates

Updates findest du unter **Einstellungen > Updates**. Starte Home Assistant nach der Installation neu.

Für manuelle Tests kopiere `custom_components/tfa_me` in das Verzeichnis `custom_components` deiner Home-Assistant-Konfiguration und starte Home Assistant neu.

## Dokumentation

[Vollständige Bedienungsanleitung](docs/guide.de.md): unterstützte Modelle, Stationskonfiguration, Maßeinheiten, Entitätsnamen, Symbole und Fehlerbehebung.

![Local-API-Einstellungen](docs/images/tfa_me_local_api_activation.png)

## Support

Melde Fehler über den [Issue-Tracker](https://github.com/DrMatthiasBlaschke/tfa_me/issues). Gib deine Home-Assistant-Version, Integrationsversion, den Stationstyp und die Firmware-Version an. Entferne vertrauliche Netzwerkinformationen aus den Protokollen.

## Entwicklung

Siehe [Entwicklungshinweise (Englisch)](docs/development.md). Die Integration verwendet `tfa-me-ha-local==1.0.12` von PyPI.
