# Designrichtlinie der OpenKNX-Gerätefamilie

Diese Regeln gelten für **alle** eigenen OpenKNX-Geräte (Heizungsaktor, Schaltaktor, LED-Dimmer und künftige Geräte). Sie sorgen dafür, dass die Geräte im Verteiler gleich aussehen, gleich verdrahtet werden und dieselbe technische Basis nutzen. Neue Geräte und Varianten werden zuerst gegen diese Liste geprüft.

## 1. Optik
| Regel | Umsetzung |
|---|---|
| Gehäuse **schwarz**, Schrift **weiß** | Gehäuse aus schwarzem PETG/ASA; Beschriftung als eigener Körper (`*_schrift.stl`) im Zweifarbdruck (AMS/MMU) in Weiß, 0,6 mm tief eingelegt |
| Platinen schwarz | Lötstopplack schwarz, Bestückungsdruck weiß (JLCPCB-Option) |
| Einheitliche Schrift | Liberation Sans (Bold für Nummern/Titel) |
| Frontkappe | Magnetisch (4 × Magnet Ø 6 × 2 mm in der Kappe, Stahlscheiben Ø 8 × 1 mm im Oberteil), mit Gerätename, Kanalnummern 1…n, „OpenKNX“-Schriftzug |
| Status je Kanal | 2 Lichtpunkte nebeneinander über dem Kanaltaster, Kanalnummer darüber |
| Bauform | DIN 43880, Breite in TE × 17,5 mm (+1 mm), Buckel 45 mm, Höhe max. 63 mm, Hutschiene **und** Aufputz |

## 2. Anschlüsse
| Regel | Umsetzung |
|---|---|
| **WAGO-Hebelklemmen** | Serie 2601 (bis 1,5 mm²) für Signale/Lasten bis 0,5 A, größere Serien je nach Strom; Drahteinführung von oben bzw. unten, Hebel auf der Schulter |
| **Eingänge unten** | Alles, was von der Sicherung (LS oder FI) bzw. von einer Versorgung kommt, sitzt an der **Unterseite** |
| **Abgänge oben** | Alles, was zu den Reihenklemmen/Verbrauchern geht, sitzt an der **Oberseite** |
| **L + N doppelt** | Netzeinspeisung immer als **L L N N** (je zwei Klemmen), damit mehrere Aktoren durchgebrückt werden können |
| **KNX-Anschluss immer unten** | Die KNX-Busklemme sitzt bei jedem Gerät im **unteren Teil**, links am Buckel (Unterseite der Frontplatine) |
| **Versorgung und KNX auf derselben Seite** | Netzversorgung (L L N N) ebenfalls **unten** – alle Zuleitungen kommen von unten |
| **USB-C** | Jedes Gerät hat USB-C zum Firmware-Aufspielen, erreichbar unter der Magnetkappe |
| Reihenfolge links → rechts | Unten: L L N N · (weitere Einspeisungen) · Sensoreingänge (z. B. 1-Wire) ganz rechts. Oben: Kanäle 1 … n aufsteigend |

## 3. Elektronik-Basis (gleich in allen Geräten)
| Baustein | Festlegung |
|---|---|
| KNX | NanoBCU V2 (OpenKNX, NCN5130), steckbar auf der Unterseite der Frontplatine |
| MCU | Seeed **XIAO RP2040** (USB-C, Flash, Regler auf dem Modul); Firmware auf Basis OpenKNX |
| Elektronikversorgung | KNX **plus** gekapseltes 230-V-Netzteil (z. B. HLK-2M05), Diode-ODER auf 5 V |
| Aufbau | Zwei Platinen: Basis (Leistung, Klemmen) + Front (MCU, LEDs, Tasten, KNX), verbunden über 16-poliges Flachbandkabel mit **einheitlicher Belegung** (siehe unten) |
| Anzeige | Adressierbare RGB-LEDs WS2812B-2020, eine Datenleitung |
| Tasten | I²C-Portexpander PCA9555 (Adresse 0x20) |
| Sensorik | 1-Wire über DS2484 (I²C 0x18), kompatibel zum OpenKNX-OneWire-Modul |
| Isolation | SELV ↔ Netz ≥ 6,4 mm (verstärkt), Frässchlitze unter Trennbauteilen |
| Fertigung | JLCPCB, 2 Lagen, SMD-Bestückung oben, THT/Module von Hand |

### Einheitliche Verbindung Front ↔ Basis (16-polig)
| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | +5 V | 2 | +5 V |
| 3 | GND | 4 | GND |
| 5 | +3V3 | 6 | GND |
| 7 | SCK | 8 | Daten zur Basis (SDO) |
| 9 | LATCH | 10 | Ausgänge freigeben (OE, low-aktiv) |
| 11 | Versorgung vorhanden (Sense) | 12 | Analog (z. B. Strommessung) |
| 13 | GND | 14 | GND |
| 15 | I²C SDA | 16 | I²C SCL |

Damit kann eine Frontplatine (mit angepasster Firmware) für mehrere Basisplatinen verwendet werden.

## 4. Gemeinsame Dateien
- Footprints: `hardware/kicad/lib/HZA.pretty` (WAGO 2601, KNX-Klemme, XIAO RP2040, HV-SOT-223, Sicherung 2410). Sobald ein zweites Gerät sie nutzt, in ein eigenes Repository `OpenKNX-Common` auslagern und als Git-Submodul einbinden.
- Gehäuse: Parameter (TE, Höhen, Magnetpositionen, Schrift) stehen oben in `generator/housing.py`; für andere Geräte nur Klemmen und Kanalraster austauschen.

## 5. Stand der Geräte
| Gerät | Repository | Hinweis |
|---|---|---|
| Heizungsaktor HZA-12 | dieses | siehe Abweichungen in `docs/07-Offene-Punkte.md` |
| Schaltaktor 12-fach | – | an diese Richtlinie anpassen (KNX unten, schwarz/weiß) |
| LED-Dimmer 12-fach | – | an diese Richtlinie anpassen (KNX war oben links geplant → jetzt unten) |
