# OpenKNX-Heizungsaktor HZA-12

KNX-Heizungsaktor mit **12 Kanälen in 6 TE** für thermoelektrische Stellantriebe **24 V AC/DC oder 230 V AC**, mit **1-Wire-Eingang** für Vor- und Rücklauftemperaturen. Teil einer OpenKNX-Gerätefamilie (Heizungsaktor, Schaltaktor, LED-Dimmer) mit gemeinsamer technischer Basis und gleicher Optik.

> **Umstellung auf die gemeinsame Controllerfront (Designrichtlinie 4. Fassung, 12.12.2026):** NanoBCU, RP2040, USB-C und adressierbare RGB-LEDs wandern auf die Frontplatine, die Trennung (ISO7762) auf die Basis, die Basis hat keinen eigenen Controller mehr. Konzept, Blockschaltbild und Pinbelegung: [`common/controllerfront/`](common/controllerfront/README.md). Die KiCad-Daten dieses Geräts sind noch auf dem alten Stand und werden nachgezogen.

![Gehäuse](gehaeuse/HZA12_Gehaeuse_Vorschau.png)

> **Status:** Entwurf v1.0 – noch nicht als Muster gebaut, Firmware fehlt. Vor einer Bestellung `docs/offene-punkte.md` lesen.
> ⚠️ 230-V-Gerät: Aufbau, Prüfung und Einbau nur durch eine Elektrofachkraft. Prototyp ohne Zulassung.

## Eckdaten
| | |
|---|---|
| Kanäle | 12 × Halbleiterausgang (MOSFET hinter Gleichrichter), geräuschlos, PWM-fähig |
| Lastspannung | 24 V AC/DC oder 230 V AC (gemeinsam), bis 0,5 A je Kanal, 4 A gesamt |
| Schutz/Diagnose | Kurzschlussabschaltung je Kanal, Summenstrommessung → Überlast, Antrieb fehlt, Ux fehlt |
| Fühler | 1-Wire (z. B. DS18B20 Vor-/Rücklauf) |
| Bedienung | je Kanal Taster + 2 RGB-LEDs, PROG-Taster |
| Elektronik | Seeed XIAO RP2040 (USB-C), NanoBCU V2, Netzteil HLK-2M05 |
| Anschlüsse | WAGO-Hebelklemmen; **unten:** L L N N (durchbrückbar), KNX, 1-Wire · **oben:** Kanäle 1–12 |
| Gehäuse | 6 TE, Hutschiene oder Aufputz, schwarz mit weißer Schrift, Magnet-Frontkappe |

## Inhalt
| Ordner | Inhalt |
|---|---|
| [`common/`](common) | gemeinsame Bausteine der OpenKNX-Familie (Controllerfront, Designrichtlinie) – in allen Geräte-Repos gleich |
| [`docs/`](docs) | Konzept, Hardware, Sicherheit, Varianten, Fertigung, Gehäuse, Generator, Designrichtlinie |
| [`gen/`](gen) | Python-Generatoren für Schaltplan, Layout, Fertigung, Gehäuse |
| [`lib/`](lib) | Footprints (KiCad) |
| [`leistung/`](leistung) | KiCad-Projekt Grundplatine (Basis) + Schaltplan-PDF |
| [`front/`](front) | KiCad-Projekt Frontplatine + Schaltplan-PDF |
| [`fertigung/`](fertigung) | Gerber, BOM, CPL für JLCPCB |
| [`gehaeuse/`](gehaeuse) | OpenSCAD-Quelle, STL (Gehäuse + Schrift für Zweifarbdruck) |
| [`firmware/`](firmware) | OpenKNX-Firmware (folgt) |

## Dokumentation
- [Designrichtlinie der OpenKNX-Familie](docs/openknx-designrichtlinie.md) · [Controllerfront](common/controllerfront/README.md)
- [Konzept und ETS-Applikation](docs/konzept.md) · [Hardware](docs/hardware.md) · [Sicherheit](docs/sicherheit.md)
- [Varianten ableiten](docs/varianten.md) · [Fertigung](docs/fertigung.md) · [Gehäuse](docs/gehaeuse.md) · [Generator](docs/generator.md) · [Offene Punkte](docs/offene-punkte.md)

## Platinen
| Basis (Leistungsteil) | Front (Logik, Anzeige, KNX) |
|---|---|
| ![Basis](docs/bilder/HZA12_Base_Layout.png) | ![Front](docs/bilder/HZA12_Front_Layout.png) |

## Lizenz
Hardware (KiCad, Gehäuse, Dokumentation): **CERN-OHL-S-2.0** · Skripte im Ordner `gen/`: **GPL-3.0-or-later** – siehe [LICENSE](LICENSE).
Der Footprint der KNX-Klemme stammt aus der [OpenKNX-KiCad-Lib](https://github.com/OpenKNX).
