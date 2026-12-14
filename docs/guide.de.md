# TFA.me — Bedienungsanleitung

[English](guide.md) | [Deutsch](guide.de.md)

Die **TFA.me-Integration** bindet die **TFA.me**-Geräte (WLAN-Wetterstationen und Messsensoren) von [TFA Dostmann](https://www.tfa-dostmann.de/en/) ein. Das **TFA.me-System** bietet mehrtägige Wettervorhersagen und eine präzise Überwachung lokaler Messwerte in Verbindung mit einer leistungsfähigen Online-Plattform.

## Funktionsweise

Die meisten **TFA.me-Stationen** messen intern Temperatur und Luftfeuchtigkeit sowie je nach Modell weitere Messgrößen. Jede Station verfügt außerdem über einen 868-MHz-Funkempfänger für externe Temperatur-, Luftfeuchtigkeits-, Wind-, Regen- und Wassersensoren.

Die internen und externen Messwerte werden teilweise auf dem Display angezeigt und an die [**TFA.me-Cloud**](https://go.tfa.me) übertragen. Beim Empfang ergänzt die Station den aktuellen Zeitstempel (UTC) und den RSSI-Wert (Radio Signal Strength Indicator) des 868-MHz-Funksignals.

Jede Station kann zudem die neuesten Messwerte in einer Tabelle speichern und über einen integrierten Webserver für Home Assistant bereitstellen. Home Assistant kann die Messdaten somit direkt und lokal über das Netzwerk (WLAN) abfragen.

## Voraussetzungen

Stelle vor dem Hinzufügen der Integration sicher, dass:

1. Deine TFA.me-Station mit deinem lokalen WLAN verbunden ist.
2. Home Assistant die Station über das lokale Netzwerk erreichen kann.
3. Die **Local API** in den Netzwerkeinstellungen der Station aktiviert ist.

Die **Local API** ist standardmäßig deaktiviert und muss manuell aktiviert werden.

Folge vor der Einrichtung den Anweisungen unter [Station: Grundkonfiguration](#station-grundkonfiguration).

## Unterstützte TFA.me-Geräte

Derzeit (Winter 2026) werden folgende [TFA.me-Stationen und Sensoren](https://www.tfa-dostmann.de/en/produkte/wetterstationen/wetterstationen-wlan/tfa-me/) unterstützt. Das Sortiment wird kontinuierlich erweitert.

<details>
<summary>Liste der Stationen und Sensoren ...</summary>

[TFA.me](https://www.tfa-dostmann.de/en/produkte/wetterstationen/wetterstationen-wlan/tfa-me/) Stationsübersicht 

Stationen mit internen Messwerten liefern diese zyklisch alle 5 Minuten: 

- [ID 01](https://www.tfa-dostmann.de/en/produkt/wlan-gateway-tfa-me-id-01-35-8103) (Temperatur, Luftfeuchtigkeit) 
- [ID 02](https://www.tfa-dostmann.de/en/product/wifi-wireless-weather-station-tfa-me-id-02-35-8100) (Temperatur, Luftfeuchtigkeit) 
- [ID 03](https://www.tfa-dostmann.de/en/produkt/wlan-funk-wetterstation-tfa-me-id-03-35-8101/) (Temperatur, Luftfeuchtigkeit) 
- [ID 04](https://www.tfa-dostmann.de/en/produkt/wlan-funk-wetterstation-tfa-me-id-04-35-8102/) (Temperatur, Luftfeuchtigkeit) 
- [ID 05](https://www.tfa-dostmann.de/en/product/wifi-wireless-weather-station-tfa-me-id-05-35-8106/) (Temperatur, Luftfeuchtigkeit, Luftdruck)
- [ID 06](https://www.tfa-dostmann.de/en/product/wifi-wireless-weather-station-tfa-me-id-06-35-8108/) (Temperatur, Luftfeuchtigkeit) 
- [ID 07](https://www.tfa-dostmann.de/en/product/wifi-wireless-weather-station-tfa-me-id-07-35-8107/) (Temperatur, Luftfeuchtigkeit) 
- [ID 08](https://www.tfa-dostmann.de/en/product/wifi-wireless-weather-station-tfa-me-id-08-35-8105/) (Temperatur, Luftfeuchtigkeit) 
- [ID 09](https://www.tfa-dostmann.de/en/product/wifi-wireless-weather-station-tfa-me-with-pool-transmitter-id-09-35-8114/) (Temperatur, Luftfeuchtigkeit) 
- [ID 10](https://www.tfa-dostmann.de/en/product/wifi-gateway-tfa-me-id-10-35-8115/) (-) 


[TFA.me](https://www.tfa-dostmann.de/en/produkte/wetterstationen/wetterstationen-wlan/tfa-me/) Sensorübersicht

Alle 868-MHz-Sensoren übertragen zyklisch folgende Messwerte in einem Datensatz: 


- [ID A0](https://www.tfa-dostmann.de/en/product/temperature-humidity-transmitter-id-a0-30-3900/) (Temperatur, Luftfeuchtigkeit (TX=5))
- [ID A1](https://www.tfa-dostmann.de/en/product/rain-transmitter-tfa-me-id-a1-30-3903/) (Regen, (TX=120))
- [ID A2](https://www.tfa-dostmann.de/en/product/wind-meter-tfa-me-id-a2-30-3904/) (Windrichtung, Windgeschwindigkeit, Windböe (TX=5)
- [ID A3](https://www.tfa-dostmann.de/en/product/2-fold-temperature-transmitter-with-waterproof-cable-sensor-id-a3-30-3902/) (Temperatur, Kabelfühler-Temperatur (TX=5)
- [ID A4](https://www.tfa-dostmann.de/en/product/professional-temperature-humidity-transmitter-with-waterproof-cable-sensor-id-a4-30-3905/) (Temperatur, Luftfeuchtigkeit, Kabelfühler-Temperatur (TX=1))
- [ID A5](https://www.tfa-dostmann.de/en/product/temperature-transmitter-id-a5-30-3901/) (Temperatur (TX=5))
- [ID A5](https://www.tfa-dostmann.de/en/product/pool-transmitter-tfa-me-id-a5-pool-30-3907/) (Temperatur (Pool) (TX=5))
- [ID A6](https://www.tfa-dostmann.de/en/product/professional-temperature-humidity-transmitter-id-a6-30-3906/) (Temperatur, Luftfeuchtigkeit (TX=1))


- ID A7 (Wasserkontakt (TX=120); sendet auch sofort beim Wechsel von trocken zu nass oder nass zu trocken.)

(**TX**: Sendeintervall in Minuten)

Alle Sensoren liefern zusätzlich einen Batteriestatus.

</details>

## Station: Grundkonfiguration

**Schnellstart:**

<details>
<summary>1. Station mit dem WLAN verbinden</summary>

**Hinweis:** Wenn deine Station bereits mit dem WLAN verbunden ist, kannst du diesen Schritt überspringen. Andernfalls folge den Anweisungen in den oben genannten Geräteunterlagen. Grundsätzlich funktioniert es so:

1. Netzteil anschließen und Batterien einlegen.
2. Die **Wi-Fi-Taste** im Batteriefach 5 Sekunden gedrückt halten, bis ein **Signalton** ertönt.
3. Öffne die WLAN-Einstellungen deines Smartphones, Tablets oder PCs und suche das Netzwerk **TFA-ME-ID-XXX-XXX-XXX**. XXX-XXX-XXX ist die neunstellige Seriennummer deiner Station.
4. Verbinde dein Gerät mit diesem WLAN.
5. Öffne einen Browser und gib **192.168.8.1** oder **me.local** ein.
6. Wähle dein WLAN aus der Liste aus, gib das Passwort ein und drücke **Submit**.
7. Warte einige Sekunden, bis die Station mit deinem WLAN verbunden ist.

</details>

<details>
<summary>2. Home-Assistant-Funktion der Station aktivieren</summary>

**Über die Netzwerkeinstellungen der Station:**

Die Home-Assistant-Funktion ist standardmäßig deaktiviert. Öffne einen Browser und gib die **IP-Adresse** oder den **mDNS-Namen** deiner Station ein, um die internen Einstellungsseiten aufzurufen.

**IP-Adresse:** Halte die Taste **+** gedrückt, bis die IP-Adresse angezeigt wird. Beispiel: **192.168.1.35**.

**mDNS-Name:** Die Seriennummer steht auf einem Aufkleber auf der Rückseite der Station. Beispiel: **tfa-me-05B-3E4-E44.local**.

1. Klicke auf der Hauptseite auf **Network settings**.
2. Stelle **Local API** auf **Yes** und drücke **Submit**, um die Home-Assistant-Funktion zu aktivieren.

**Netzwerkeinstellungen:**
<p>
  <img src='images/tfa_me_local_api_activation.png' width=50% height=50% alt='TFA.me-Netzwerkeinstellungen mit der Option Local API' />
</p>

3. Optional: Öffne über **HA menu** das Hauptmenü (**IP/ha_menu** oder **tfa-me-XXX-XXX-XXX.local/ha_menu**).

Die Station ist nun vorbereitet. Sie erstellt eine Tabelle mit allen Messwerten der Station und der Sensoren. Anfangs kann die Liste leer sein, weil noch keine Sensorwerte empfangen wurden. Warte einige Minuten. Bei vielen Sensoren dauert dies bis zu 5 Minuten, bei längeren Sendeintervallen entsprechend länger.

Die Messwertliste findest du auch unter **Sensors table**:

<p>
  <img src='images/tfa_me_sensor_table.png' width=100% height=100% alt='TFA.me-Sensortabelle mit Messwerten der Station und Sensoren' />
</p>

**Über das Home-Assistant-Menü der Station:**

Du kannst das gesamte Home-Assistant-Menü auch direkt aufrufen, indem du die IP-Adresse oder den mDNS-Namen mit dem Pfad **/ha_menu** eingibst:

- **IP/ha_menu**
- **tfa-me-XXX-XXX-XXX.local/ha_menu**, wobei XXX-XXX-XXX die neunstellige Seriennummer ist.

**IP-Adresse:** Halte **+** gedrückt, bis die IP angezeigt wird. Beispiel: **192.168.1.42/ha_menu**.

**mDNS-Name:** Die Seriennummer steht auf der Rückseite. Beispiel: **tfa-me-017-654-321.local/ha_menu**.

1. Öffne **All settings**.
2. Stelle **HA on** auf **yes**, um die Home-Assistant-Funktion zu aktivieren.
3. Drücke **Submit**.
4. Optional: Lege die maximale Anzahl der Sensoren fest, die die Station speichern soll. Bei einer Station und N externen Sensoren beträgt die Tabellengröße (N+1). Gib diesen Wert in **Resize HA table** ein und drücke **Resize**. Standardwert: 25, Minimum: 2, Maximum: 75.

</details>

<details>
<summary>3. Alle externen Sensoren aktivieren (Batterien einlegen)</summary>

**Hinweis:** Wenn deine Sensoren bereits verfügbar sind, kannst du diesen Schritt überspringen. Andernfalls lege die Batterien in alle gewünschten Sensoren ein.

</details>

## Integration installieren

Folge der [Installationsanleitung](../README.de.md#installation), bevor du deine Station hinzufügst.

<details>
<summary>4. TFA.me-Integration zu Home Assistant hinzufügen</summary>

Nach der Installation und dem Neustart können Stationen, die den Zeroconf-Dienst `_tfa_me._tcp.local.` veröffentlichen, unter **Einstellungen > Geräte & Dienste > Entdeckt** erscheinen. Wähle **Hinzufügen**. Das Eingabefeld enthält die erkannte IP-Adresse und Stations-ID, getrennt durch `or`. Lösche den nicht gewünschten Wert einschließlich des Trennworts. Falls keine automatische Erkennung möglich ist, füge TFA.me über **Integration hinzufügen** manuell hinzu. Bereits konfigurierte Stationen werden nicht erneut angeboten; der gespeicherte Host wird durch die Erkennung nicht geändert.

Folge dem Einrichtungsdialog:

1. Erforderlich: Gib die IP-Adresse oder die neunstellige Seriennummer **XXX-XXX-XXX** ein. Halte **+** gedrückt, um die IP-Adresse anzuzeigen. Die Seriennummer steht auf der Rückseite der Station.
2. Erforderlich: Bestätige mit **OK**.

Die Integration fragt beim Start die Sensorliste und Messdaten ab. Bei Erfolg erscheint die Liste der hinzugefügten Sensoren. Die Integration erzeugt alle Entitäten (siehe Abschnitt **Entitäten**) und aktualisiert sie jede Minute.

Nach Abschluss der Einrichtung steht die **TFA.me**-Integration zur Verfügung.

**Empfehlungen**

- Die Stationen beziehen ihre IP-Adresse standardmäßig über DHCP. Diese kann sich im Betrieb ändern, sodass Home Assistant die Station nicht mehr erreicht. Daher empfehlen wir die Seriennummer. Die Integration verwendet dann den mDNS-Namen **tfa-me-XXX-XXX-XXX.local**.
- Bei Problemen mit DHCP oder mDNS empfehlen wir eine statische/feste IP-Adresse.

</details>

<details>
<summary>5. Vorhersageort und Zeitzone einstellen</summary>

**Hinweis:** Ist der Vorhersageort bereits eingestellt, kannst du diesen Schritt überspringen. Andernfalls folge den Geräteunterlagen. Grundsätzlich funktioniert es so:

1. Öffne [go.tfa.me](https://go.tfa.me) im Browser, um das **TFA.me-Portal** aufzurufen.
2. Klicke auf **Set Location**.
3. Gib die Geräte-ID (**XXX-XXX-XXX**) ein und drücke **Search**.
4. Drücke die **Wi-Fi-Taste** im Batteriefach der Station.
5. Wähle deinen Standort auf der Karte oder gib deine Adresse ein.
6. Drücke **Location from address** oder **Location from browser**.
7. Drücke **Save**.
8. Drücke erneut die **Wi-Fi-Taste** an der Station, um die Standorteinstellungen zu bestätigen.

Die Station ist nun konfiguriert und sollte die korrekte lokale Uhrzeit und das Datum anzeigen.

</details>

... und jetzt kannst du die vielfältigen Möglichkeiten von Home Assistant nutzen!

Für die Schritte 1 und 5 beachte die Anweisungen in den folgenden Gerätehandbüchern (PDF):

- Station ID 01: [Kurzanleitung](https://com-tradebyte-core-tbone-media-live.s3.eu-central-1.amazonaws.com/media/1768/32490-b4d9233472652.pdf) oder [Bedienungsanleitung](https://com-tradebyte-core-tbone-media-live.s3.eu-central-1.amazonaws.com/media/1768/32424-7339452064962.pdf)
- Station ID 02: [Kurzanleitung](https://com-tradebyte-core-tbone-media-live.s3.eu-central-1.amazonaws.com/media/1768/32488-a599999684365.pdf) oder [Bedienungsanleitung](https://com-tradebyte-core-tbone-media-live.s3.eu-central-1.amazonaws.com/media/1768/32416-0f0f952028916.pdf)
- Station ID 03: [Kurzanleitung](https://com-tradebyte-core-tbone-media-live.s3.eu-central-1.amazonaws.com/media/1768/32486-da31350748054.pdf) oder [Bedienungsanleitung](https://com-tradebyte-core-tbone-media-live.s3.eu-central-1.amazonaws.com/media/1768/32420-99cd613999497.pdf)
- Station ID 04: [Kurzanleitung](https://com-tradebyte-core-tbone-media-live.s3.eu-central-1.amazonaws.com/media/1768/32492-a085903128848.pdf) oder [Bedienungsanleitung](https://com-tradebyte-core-tbone-media-live.s3.eu-central-1.amazonaws.com/media/1768/32432-3e4d128334262.pdf)
- Station ID 05: [Kurzanleitung](https://com-tradebyte-core-tbone-media-live.s3.eu-central-1.amazonaws.com/media/1768/34198-944a947928662.pdf) oder [Bedienungsanleitung](https://com-tradebyte-core-tbone-media-live.s3.eu-central-1.amazonaws.com/media/1768/34399-74f7762616136.pdf)
- Station ID 06: [Kurzanleitung](https://com-tradebyte-core-tbone-media-live.s3.eu-central-1.amazonaws.com/media/1768/34202-71a5856072875.pdf) oder [Bedienungsanleitung](https://com-tradebyte-core-tbone-media-live.s3.eu-central-1.amazonaws.com/media/1768/35414-a909941974324.pdf)
- Station ID 07: [Kurzanleitung](https://com-tradebyte-core-tbone-media-live.s3.eu-central-1.amazonaws.com/media/1768/34200-288c483905760.pdf) oder [Bedienungsanleitung](https://com-tradebyte-core-tbone-media-live.s3.eu-central-1.amazonaws.com/media/1768/34424-d78e410099867.pdf)
- Station ID 08: [Kurzanleitung](https://com-tradebyte-core-tbone-media-live.s3.eu-central-1.amazonaws.com/media/1768/34196-acf3991570949.pdf) oder [Bedienungsanleitung](https://com-tradebyte-core-tbone-media-live.s3.eu-central-1.amazonaws.com/media/1768/34401-bd01469523753.pdf)
- Station ID 09: [Kurzanleitung](https://com-tradebyte-core-tbone-media-live.s3.eu-central-1.amazonaws.com/media/1768/35226-d658851664326.pdf) oder [Bedienungsanleitung](https://com-tradebyte-core-tbone-media-live.s3.eu-central-1.amazonaws.com/media/1768/35415-7d3a359210496.pdf)
- Station ID 10: [Kurzanleitung](https://com-tradebyte-core-tbone-media-live.s3.eu-central-1.amazonaws.com/media/1768/35227-9d35443808053.pdf) oder Bedienungsanleitung (demnächst verfügbar)

## Unterstützte Funktionen

<details>
<summary>Entitätsnamen und IDs</summary>

Typischerweise hast du eine Station und mehrere Sensoren. Bei mehreren Stationen können Sensoren von mehr als einer Station empfangen werden. TFA.me-Gerätenamen enthalten sowohl die Sensor-ID als auch die ID der empfangenden Station. So kann Home Assistant denselben Sensor bei Empfang durch mehrere Stationen unterscheiden.

Die Integration erzeugt Gerätenamen nach folgendem Schema:

`TFA.me <Sensor-ID> (<Station-ID>)`

- `Sensor-ID`: Seriennummer des Sensors im Format `XXX-XXX-XXX`.
- `Station-ID`: Seriennummer der empfangenden Station ohne Bindestriche `YYYYYYYYY`.

Home Assistant erzeugt Entitäts-IDs automatisch anhand der Geräte- und Entitätsnamen. Typischerweise sehen sie so aus:

`sensor.tfa_me_<Sensor-ID>_<Station-ID>_<Measurement>`

- `Sensor-ID`: Seriennummer des Sensors im Format `xxx_xxx_xxx`.
- `Station-ID`: Seriennummer der empfangenden Station `yyyyyyyyy`.
- `Measurement`: Bezeichnung der Messgröße.

Die folgenden Entitäts-IDs sind typische Beispiele für ein englischsprachiges System. Tatsächliche IDs können abhängig von der automatischen Namensvergabe und vorhandenen Entitäten abweichen.

**Hinweis:** Beim Anlegen neuer Entitäten erzeugt Home Assistant die Entitäts-IDs anhand der Systemsprache und des eingestellten Entitäts-ID-Formats. Ein Luftfeuchtigkeitssensor kann beispielsweise auf einem englischsprachigen System die Endung `_humidity` und auf einem deutschsprachigen System die Endung `_luftfeuchtigkeit` besitzen.

Bestehende Entitäts-IDs bleiben bei einer Aktualisierung der Integration oder einer Änderung der Systemsprache normalerweise erhalten. Die internen Unique-IDs der TFA.me-Integration sind sprachunabhängig.

**Beispiel 1:** Ein Temperatur-/Luftfeuchtigkeitssensor mit ID `A01-234-567` empfangen von Station `017-654-321`.

Erzeugter Gerätename: `TFA.me A01-234-567 (017654321)`

Typische Entitäts-IDs:

- `sensor.tfa_me_a01_234_567_017654321_temperature`
- `sensor.tfa_me_a01_234_567_017654321_humidity`
- `sensor.tfa_me_a01_234_567_017654321_rssi`
- `sensor.tfa_me_a01_234_567_017654321_battery_status`

**Beispiel 2:** Derselbe Temperatur-/Luftfeuchtigkeitssensor mit ID `A01-234-567` empfangen von einer anderen Station mit ID `031-654-321`.

Erzeugter Gerätename: `TFA.me A01-234-567 (031654321)`

Typische Entitäts-IDs:

- `sensor.tfa_me_a01_234_567_031654321_temperature`
- `sensor.tfa_me_a01_234_567_031654321_humidity`
- `sensor.tfa_me_a01_234_567_031654321_rssi`
- `sensor.tfa_me_a01_234_567_031654321_battery_status`

</details>

<details>
<summary>Tatsächliche Entitäts-ID ermitteln</summary>

Öffne **Einstellungen > Geräte & Dienste**, wähle die **TFA.me**-Integration und öffne das entsprechende Gerät und die Entität. Verwende für Automatisierungen, Skripte und Dashboards immer die von Home Assistant angezeigte Entitäts-ID.

</details>

<details>
<summary>Übersicht aller Stations- und Sensorentitäten</summary>

Die folgende Übersicht enthält die unterstützten Messgrößen. Home Assistant erzeugt die Entitäts-IDs automatisch. Sie enthalten typischerweise die Sensor-ID und den Namen der Messgröße, können jedoch je nach Gerätenamen und vorhandenen Entitäten abweichen. Die folgenden Messgrößenbezeichnungen sind daher keine garantierten Endungen der Entitäts-IDs.

- ID 01: `temperature`, `humidity`, `rssi`, `lowbatt`
- ID 02: `temperature`, `humidity`, `rssi`, `lowbatt`
- ID 03: `temperature`, `humidity`, `rssi`, `lowbatt`
- ID 04: `temperature`, `humidity`, `rssi`, `lowbatt`
- ID 05: `temperature`, `humidity`, `barometric_pressure`, `rssi`, `lowbatt`
- ID 06: `temperature`, `humidity`, `rssi`, `lowbatt`
- ID 07: `temperature`, `humidity`, `rssi`, `lowbatt`
- ID 08: `temperature`, `humidity`, `rssi`, `lowbatt`
- ID 09: `temperature`, `humidity`, `rssi`, `lowbatt`
- ID 10: `rssi`


- ID A0: `temperature`, `humidity`, `rssi`, `lowbatt` 
- ID A1: `rain`, `rssi`, `lowbatt`
- ID A2: `wind_direction`, `wind_direction_deg`, `wind_speed`, `wind_gust`, `rssi`, `lowbatt`
- ID A3: `temperature`, `temperature_probe`, `rssi`, `lowbatt`
- ID A4: `temperature`, `humidity`, `temperature_probe`, `rssi`, `lowbatt`
- ID A5: `temperature`, `rssi`, `lowbatt`
- ID A6: `temperature`, `humidity`, `rssi`, `lowbatt`
- ID A7: `water_contact` (Binärsensor), `rssi`, `lowbatt`

</details>

<details>
<summary>Übersicht der Maßeinheiten aller Stations- und Sensorentitäten</summary>

Die ursprünglichen Maßeinheiten sind metrisch. Home Assistant kann sie für die Anzeige umrechnen.

- `temperature`, `temperature_probe` in **°C**: Temperatur
- `humidity` in **%**: Relative Luftfeuchtigkeit
- `barometric_pressure` in **hPa**: Luftdruck
- `co2` in **ppm**: Kohlendioxidkonzentration
- `rain` in **mm**: Niederschlagsmenge (Absolutwert)
- `water_contact`: Feuchtigkeits-Binärsensor, trocken (`off`) oder nass (`on`). Der A7 sendet alle 120 Minuten und sofort bei beiden Zustandswechseln. Home Assistant fragt jede Minute ab, daher kann es etwa eine Minute dauern, bis Änderungen angezeigt werden. Der Wasserkontakt wird nicht verfügbar, wenn sein letzter Messwert älter als 14.430 Sekunden (240 Minuten und 30 Sekunden) ist.
- `rssi`: **Einheitenlose Signalstärkeskala**<br>Theoretischer Bereich: 0 (schlecht) ... 255 (sehr gut)<br>Praktischer Bereich: 80 (schlecht) ... 230 (sehr gut)
- `lowbatt`: Batteriestatussensor mit folgenden Zuständen:
  - `ok`: Batteriestand ist gut.
  - `low`: Batteriestand ist niedrig.
  - `critical`: Batteriestand ist kritisch niedrig.
  - `missing`: Batterien fehlen oder wurden entfernt.
- `wind_speed`, `wind_gust` in **m/s**: Windgeschwindigkeit als Mittelwert der letzten Messperiode, Windböe als Maximum.
- `wind_direction`: Windrichtung mit 16 möglichen Zuständen. Die Station meldet numerische Werte von 0 bis 15, die Home Assistant in Himmelsrichtungen umwandelt:<br>
  0 = `n` (N), 1 = `nne` (NNE), 2 = `ne` (NE), 3 = `ene` (ENE),
  4 = `e` (E), 5 = `ese` (ESE), 6 = `se` (SE), 7 = `sse` (SSE),
  8 = `s` (S), 9 = `ssw` (SSW), 10 = `sw` (SW), 11 = `wsw` (WSW),
  12 = `w` (W), 13 = `wnw` (WNW), 14 = `nw` (NW), 15 = `nnw` (NNW).<br>
  **Hinweis:** Home Assistant stellt die Himmelsrichtungen bereit, nicht die numerischen Werte.
- `wind_direction_deg` in **Grad (°)**: Windrichtung von 0° bis 337,5° in Schritten von 22,5°.<br>Beispiele: 0° = **N**, 22,5° = **NNE**, 45° = **NE**, ... 337,5° = **NNW**.

</details>

<details>
<summary>Weitere Informationen zu Entitäten</summary>

- Der Batteriestatus ist ein regulärer Sensor; RSSI ist als Diagnose kategorisiert.
- `rssi`-Werte der Stationen sind auf 255 gesetzt. Es handelt sich um interne Werte, die nicht über 868 MHz empfangen werden.
- Sensoren, deren Werte länger als (2 * Sendeintervall + 0,5 Minuten) nicht empfangen wurden, werden als **nicht verfügbar** markiert. Bei einem Sendeintervall von 5 Minuten geschieht dies nach (2 * 5 + 0,5) = 10,5 Minuten.
- Dynamische Symbole: Die Symbole der Messwertentitäten hängen teilweise vom Messwert selbst ab.

<details>
<summary>Liste der Entitätssymbole</summary>

Abhängig vom Messwert (Wert/Bereich):

- `temperature`
  - `mdi:thermometer` Standard (0...< 25)
  - `mdi:thermometer-high` hoch (>= 25)
  - `mdi:thermometer-low` niedrig (< 0)
- `humidity`
  - `mdi:water-percent` Standard (> 30...< 65)
  - `mdi:water-percent-alert` Warnung (0...30 or >= 65)
- `co2`
  - `mdi:molecule-co2` Standard
- `barometric_pressure`
  - `mdi:gauge` Standard
- `rssi`
  - `mdi:wifi-strength-1` Standard, schwach (0...99)
  - `mdi:wifi-strength-2` mittel (100...149)
  - `mdi:wifi-strength-3` gut (150...219)
  - `mdi:wifi-strength-4` stark (220...255)
- `lowbatt`
  - `mdi:battery` ok
  - `mdi:battery-alert` niedrig
  - `mdi:battery-sync` kritisch
  - `mdi:battery-off` fehlend
- `wind_direction`
  - `mdi:compass-outline` Standard
  - `mdi:arrow-down` N, NNE
  - `mdi:arrow-bottom-left` NE, ENE
  - `mdi:arrow-left` E, ESE
  - `mdi:arrow-top-left` SE, SSE
  - `mdi:arrow-up` S, SSW
  - `mdi:arrow-top-right` SW, WSW
  - `mdi:arrow-right` W, WNW
  - `mdi:arrow-bottom-right` NW, NNW
- `wind_speed`
  - `mdi:weather-windy` Standard
- `wind_gust`
  - `mdi:weather-windy-variant` Standard

</details>
</details>

## Fehlerbehebung

Bei Problemen eröffne bitte ein Issue im [Integrationsrepository](https://github.com/DrMatthiasBlaschke/tfa_me/issues) oder nutze die [Home-Assistant-Hilfe](https://www.home-assistant.io/help/).

## Integration entfernen

Die Integration folgt dem üblichen Verfahren zum Entfernen von Integrationen; zusätzliche Schritte sind nicht erforderlich.

Öffne **Einstellungen > Geräte & Dienste**, wähle die TFA.me-Integration, öffne das Menü des Stationseintrags und wähle **Löschen**. Um die Integration selbst zu deinstallieren, entferne sie im Marketplace und starte Home Assistant neu, falls erforderlich.

Optional: Wenn du die Home-Assistant-Funktion deiner Station nicht mehr verwendest, kannst du sie wieder deaktivieren.
