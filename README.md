# OpenKNX-Heizungsaktor HZA-12

KNX-Heizungsaktor mit **12 Kanälen in 6 TE** für thermoelektrische Stellantriebe **24 V AC/DC oder 230 V AC**, mit **1-Wire-Eingang** für Vor- und Rücklauftemperaturen. Teil einer OpenKNX-Gerätefamilie (Heizungsaktor, Schaltaktor, LED-Dimmer) mit gemeinsamer technischer Basis und gleicher Optik.

> **Umstellung auf die gemeinsame Controllerfront (Designrichtlinie 3. Fassung, 12.12.2026):** NanoBCU, RP2040, USB-C und adressierbare RGB-LEDs wandern auf die Frontplatine, die Trennung (ISO7741) auf die Basis. Konzept, Blockschaltbild und Pinbelegung: [`common/controllerfront/`](common/controllerfront/README.md). Die KiCad-Daten dieses Geräts sind noch auf dem alten Stand und werden nachgezogen.

![Gehäuse](gehaeuse/HZA12_Gehaeuse_Vorschau.png)

> **Status:** Entwurf v1.0 – noch nicht als Muster gebaut, Firmware fehlt. Vor einer Bestellung `docs/07-Offene-Punkte.md` lesen.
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
| [`docs/`](docs) | Beschreibung – zuerst die **[Designrichtlinie der Familie](docs/01-Designrichtlinie-OpenKNX-Familie.md)** |
| [`hardware/kicad/`](hardware/kicad) | KiCad-Projekte Basis- und Frontplatine, eigene Footprints |
| [`hardware/schaltplan/`](hardware/schaltplan) | Schaltpläne als PDF |
| [`hardware/fertigung/`](hardware/fertigung) | Gerber, BOM, CPL für JLCPCB |
| [`hardware/bilder/`](hardware/bilder) | Layout- und Bestückungsansichten |
| [`gehaeuse/`](gehaeuse) | OpenSCAD-Quelle, STL (Gehäuse + Schrift für Zweifarbdruck) |
| [`generator/`](generator) | Skripte, aus denen alles erzeugt wird – Grundlage für Varianten |

## Dokumentation
1. [Designrichtlinie der OpenKNX-Familie](docs/01-Designrichtlinie-OpenKNX-Familie.md)
2. [Hardware](docs/02-Hardware.md)
3. [Varianten ableiten](docs/03-Varianten.md)
4. [ETS-Applikation (Konzept)](docs/04-ETS-Applikation.md)
5. [Fertigung bei JLCPCB](docs/05-Fertigung-JLCPCB.md)
6. [Gehäuse](docs/06-Gehaeuse.md)
7. [Offene Punkte und Abweichungen](docs/07-Offene-Punkte.md)

## Platinen
| Basis (Leistungsteil) | Front (Logik, Anzeige, KNX) |
|---|---|
| ![Basis](hardware/bilder/HZA12_Base_Layout.png) | ![Front](hardware/bilder/HZA12_Front_Layout.png) |

## Lizenz
Hardware (KiCad, Gehäuse, Dokumentation): **CERN-OHL-S-2.0** · Skripte im Ordner `generator/`: **GPL-3.0-or-later** – siehe [LICENSE](LICENSE).
Der Footprint der KNX-Klemme stammt aus der [OpenKNX-KiCad-Lib](https://github.com/OpenKNX).
