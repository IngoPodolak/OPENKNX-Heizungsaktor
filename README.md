# OpenKNX-Heizungsaktor HZA-12

KNX-Heizungsaktor mit **12 Kanälen in 6 TE** für thermoelektrische Stellantriebe **24 V AC oder 230 V AC**, mit **1-Wire-Eingang** für Vor- und Rücklauftemperaturen. Teil einer OpenKNX-Gerätefamilie (Heizungsaktor, Schaltaktor, LED-Dimmer) mit gemeinsamer technischer Basis und gleicher Optik.

> **v1.1 (12.12.2026):** umgestellt auf die gemeinsame Controllerfront der Designrichtlinie (4. Fassung): ein RP2040 auf der Front, USB-C vorne, ein RGB-Lichtpunkt je Kanal; die Basis wird über SPI durch einen ISO7762 angesteuert und hat einen Wächter für den Ausfallzustand. Alle Anschlüsse nach Richtlinie: Einspeisungen, KNX und 1-Wire unten, Abgänge oben.

![Gehäuse](gehaeuse/HZA12_Gehaeuse_Vorschau.png)

> **v2.0 (12.12.2026):** Grundplatine mit **Triac-Ausgängen** wie bei gekauften Heizungsaktoren – deutlich weniger Bauteile, nur noch einseitige SMD-Bestückung. Die MOSFET-Fassung ist im Branch `v1.2-mosfet` erhalten.

> **v2.1 (12.12.2026):** Messwandler U6 im SOIC-8 statt MSOP-8 (Lieferbarkeit); Grundplatine neu verlegt, sonst unverändert.
>
> **v3.0 (14.12.2026):** Grundplatine an die **Universal-Controllerfront** angepasst: X1 sitzt jetzt am linken Rand genau unter der Front und wird **direkt gesteckt** – das Flachbandkabel entfällt. Dafür ist die KNX-Insel (1-Wire, KNX, Isolator) nach links unten gewandert, Ux/Nx mit Sicherung, Varistor und Messwiderstand nach rechts. Isolator jetzt ISO7762**F**. Eigene HZA-Frontplatine entfällt, es gilt [`common/controllerfront`](common/controllerfront/README.md).
>
> **Status:** Entwurf v3.0 – noch nicht als Muster gebaut. KNX-Firmware 0.4 (Raumregler, 1-Wire, Abgleich) liegt vor, ist aber auf dem Gerät noch nicht erprobt. Vor einer Bestellung `docs/offene-punkte.md` lesen.
> ⚠️ 230-V-Gerät: Aufbau, Prüfung und Einbau nur durch eine Elektrofachkraft. Prototyp ohne Zulassung.

## Eckdaten
| | |
|---|---|
| Kanäle | 12 × Triac-Ausgang (verschleißfrei, geräuschlos, PWM-fähig) |
| Lastspannung | 24 V AC oder 230 V AC (gemeinsam, nur Wechselspannung), bis 0,5 A je Kanal, Sicherung 4 A flink |
| Schutz/Diagnose | Summenstrommessung in zwei Bereichen (1,2 mA und 5 mA Auflösung) → Antrieb fehlt, Überlast, Kurzschluss, Ux fehlt; Sicherung auf die Triacs abgestimmt; Wächter → alle Ausgänge stromlos, wenn die Front ausfällt |
| Fühler | 1-Wire (z. B. DS18B20 Vor-/Rücklauf) |
| Bedienung | je Kanal Taster + RGB-Lichtpunkt, NETZ- und HAND-Lichtpunkt, HAND-Taste, PROG-Taster + LED |
| Elektronik | Controllerfront: RP2040 + 16 MB Flash, NanoBCU V2, USB-C vorne · Basis: 12 × BT137S-600D, TLC5925, MCP3202 + MCP6002, ISO7762F, Netzteil HLK-2M05 |
| Anschlüsse | WAGO-Hebelklemmen; **unten:** 1-Wire, KNX, L L N N und Nx Nx Ux Ux (je durchbrückbar) · **oben:** Kanäle 1–12 (A/N) |
| Gehäuse | 6 TE, Hutschiene oder Aufputz, schwarz mit weißer Schrift, Magnet-Frontkappe |

## Inhalt
| Ordner | Inhalt |
|---|---|
| [`common/`](common) | gemeinsame Bausteine der OpenKNX-Familie (Controllerfront, Designrichtlinie) – in allen Geräte-Repos gleich |
| [`docs/`](docs) | Konzept, Hardware, Sicherheit, Varianten, Fertigung, Gehäuse, Generator, Designrichtlinie |
| [`gen/`](gen) | Python-Generatoren für Schaltplan, Layout, Fertigung, Gehäuse |
| [`lib/`](lib) | Footprints (KiCad) |
| [`leistung/`](leistung) | KiCad-Projekt Grundplatine (Basis) + Schaltplan-PDF |
| [`common/controllerfront/kicad`](common/controllerfront/kicad) | KiCad-Projekt der Universal-Frontplatine (für alle Geräte gleich) |
| [`fertigung/`](fertigung) | Gerber, BOM, CPL für JLCPCB |
| [`gehaeuse/`](gehaeuse) | OpenSCAD-Quelle, STL (Gehäuse + Schrift für Zweifarbdruck) |
| [`firmware/`](firmware) | Test-Firmware für die Inbetriebnahme, KNX-Firmware (OpenKNX) mit ETS-Applikation |

## Dokumentation
- [Designrichtlinie der OpenKNX-Familie](docs/openknx-designrichtlinie.md) · [Controllerfront](common/controllerfront/README.md)
- [Konzept und ETS-Applikation](docs/konzept.md) · [Hardware](docs/hardware.md) · [Sicherheit](docs/sicherheit.md)
- [Varianten ableiten](docs/varianten.md) · [Fertigung](docs/fertigung.md) · [Gehäuse](docs/gehaeuse.md) · [Generator](docs/generator.md) · [Offene Punkte](docs/offene-punkte.md)

## Platinen
| Basis (Leistungsteil, Trennung, KNX-Klemme) | Front (Controllerfront: RP2040, NanoBCU, Anzeige, Tasten, USB-C) |
|---|---|
| ![Basis](docs/bilder/HZA12_Base_Layout.png) | ![Front](common/controllerfront/kicad/front/ansicht_vorne_hinten.png) |

## Lizenz
Hardware (KiCad, Gehäuse, Dokumentation): **CERN-OHL-S-2.0** · Skripte im Ordner `gen/`: **GPL-3.0-or-later** – siehe [LICENSE](LICENSE).
Der Footprint der KNX-Klemme stammt aus der [OpenKNX-KiCad-Lib](https://github.com/OpenKNX).
