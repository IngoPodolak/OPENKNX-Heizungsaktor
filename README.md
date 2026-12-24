<p align="center">
  <img src="gehaeuse/bilder/HZA-12_schraeg.png" alt="Heizungsaktor HZA-12" width="520">
</p>

<h1 align="center">OpenKNX Heizungsaktor HZA-12</h1>

<p align="center"><b>KNX-Heizungsaktor 12-fach · Triac-Ausgänge 24/230 V AC · Raumregelung · 1-Wire · Hutschiene 6 TE</b></p>

<p align="center">
  <img src="https://img.shields.io/badge/Status-Entwicklung-orange" alt="Status: Entwicklung">
  <img src="https://img.shields.io/badge/OpenKNX-RP2040%20%C2%B7%20NanoBCU-2ea44f" alt="OpenKNX">
  <img src="https://img.shields.io/badge/ETS-HZA--12--Heizungsaktor%200.6-informational" alt="ETS-Applikation">
  <img src="https://img.shields.io/badge/Hardware-CERN--OHL--S--2.0-blue" alt="Hardware-Lizenz">
  <img src="https://img.shields.io/badge/Software-GPL--3.0-blue" alt="Software-Lizenz">
</p>

---


> **Warnung:** Die 24-V-Ventilklemmen (Ux/Nx und die Abgänge) **immer wie 230 V behandeln**. Das Netzteil HLK-2M05 trennt nach Datenblatt nur mit 3 kV und hat keine Sicherheitszulassung, die wir gefunden haben; die Lastseite ist deshalb auch bei 24-V-Antrieben **keine** Schutzkleinspannung. Den **ersten Prototyp nur mit 24 V aus einem Trenntransformator** an Ux betreiben.

## Beschreibung

Der **HZA-12** ist ein KNX-Heizungsaktor für thermoelektrische Stellantriebe mit 12 verschleißfreien Triac-Ausgängen in 6 TE. Er regelt bis zu 12 Räume mit dem OpenKNX-Modul ClimateControl, misst Vor- und Rücklauftemperaturen über 1-Wire und gleicht die Heizkreise hydraulisch ab. Eine Summenstrommessung erkennt fehlende Antriebe, Überlast und Kurzschluss.

- **12 Triac-Ausgänge** für Stellantriebe 24 V AC oder 230 V AC (bis 0,5 A je Kanal), geräuschlos, PWM-fähig, stromlos geschlossen oder offen wählbar
- **Raumtemperaturregelung** mit dem OpenKNX-Modul **ClimateControl**: 12 Räume mit je 2 Heiz-/Kühlsystemen (PI oder Zweipunkt), Betriebsmodi, Sollwertverschiebung, Fenster offen, Heizen/Kühlen; jeder Kanal folgt intern seinem Raum
- **1-Wire-Eingang** für bis zu 16 Fühler (z. B. DS18B20 an Vor- und Rücklauf), Zuordnung über die Seriennummer
- **Hydraulischer Abgleich:** selbsttätig im Betrieb und als Messlauf mit Empfehlung für voreinstellbare Ventile
- **Diagnose:** Summenstrommessung in zwei Bereichen → Antrieb fehlt, Überlast, Kurzschluss, Ventilspannung fehlt
- **Übersichtliche Objekte:** „Ventil 3: Bad Stellwert“, „Raum 2: Küche Raumtemperatur“ mit festen Nummernblöcken
- **Sicherer Ausfallzustand:** Wächter auf der Basis schaltet alle Ausgänge stromlos, wenn die Front ausfällt

Das Gerät gehört zu einer **OpenKNX-Gerätefamilie** mit gemeinsamer Technik und Optik: Alle Geräte nutzen dieselbe
[Controllerfront](common/controllerfront/README.md) (RP2040, NanoBCU V2, USB-C, RGB-Lichtpunkt und Taster je Kanal)
und folgen derselben [Designrichtlinie](common/designrichtlinie.md) (schwarzes Gehäuse mit weißer Schrift,
WAGO-Hebelklemmen, Abgänge oben, Einspeisung und KNX unten, gleicher Platinenstapel).

> [!WARNING]
> Entwicklungsstand: Noch kein Muster gebaut, Firmware gebaut und im Ablauf simuliert, an Hardware nicht erprobt. 230-V-Gerät ohne Zulassung – Aufbau, Prüfung und Einbau nur durch eine Elektrofachkraft. Vor einer Bestellung [offene Punkte](docs/offene-punkte.md) lesen.

## Eckdaten

| Merkmal | Wert |
|---|---|
| Bauform | Hutschiene **6 TE** (oder Aufputz) · Basis 101 × 86 mm, 2 Lagen · Controllerfront 101 × 36 mm |
| Kanäle | 12 × Triac BT137S-600E, Ansteuerung über TLC5925 |
| Last | 24 V AC oder 230 V AC (gemeinsam, nur Wechselspannung), bis 0,5 A je Kanal, Sicherung 4 A flink |
| Messung | Summenstrom in zwei Bereichen (1,2 mA / 5 mA Auflösung), MCP3202 + MCP6002 |
| Fühler | 1-Wire, bis 16 Fühler (DS18B20) |
| Anschlüsse | WAGO-Hebelklemmen · **oben:** Kanäle 1–12 (A/N) · **unten:** 1-Wire, KNX, L L N N, Ux Ux Nx Nx |
| Bedienung | je Kanal Taster und RGB-Lichtpunkt, NETZ und HAND, PROG, USB-C vorne |
| Elektronik | Front: RP2040, 16 MB Flash, NanoBCU V2 · Basis: kein eigener Controller, Ansteuerung über SPI, Netzteil HLK-2M05 |
| Trennung Netz ↔ KNX | ISO7762F (verstärkt) mit Frässchlitz |
| Versorgung | Basis aus dem Netz · Front aus dem KNX-Bus |
| Firmware-Update | USB-C an der Front |
| Gehäuse | 3D-Druck, gemeinsames Hutschienengehäuse der Familie (OpenSCAD): schwarz, Schrift weiß, Akzente rot, ohne Stützen druckbar – Druckdateien (3MF) vorhanden |

## Bilder

| Gerät | Basis (Oberseite) |
|:---:|:---:|
| <img src="gehaeuse/bilder/HZA-12_vorn.png" alt="Gerät" width="420"><br><img src="gehaeuse/bilder/HZA-12_explosion.png" alt="Explosionsdarstellung" width="420"> | <img src="docs/bilder/platine_basis_oben.png" alt="Basis oben" width="420"> |
| **Basis (Unterseite)** | **Controllerfront (Ober- und Unterseite)** |
| <img src="docs/bilder/platine_basis_unten.png" alt="Basis unten" width="420"> | <img src="common/controllerfront/bilder/platine_front_oben.png" alt="Front oben" width="420"><br><img src="common/controllerfront/bilder/platine_front_unten.png" alt="Front unten" width="420"> |

<sub>Gehäuse aus `common/werkzeuge/gehaeuse.py`, Platinenansichten aus `common/werkzeuge/platinenbild.py`, beide direkt aus den KiCad-Daten: Lötstopp schwarz, Druck weiß, ENIG – wie für die Fertigung vorgesehen.</sub>

## Dokumentation

| Dokument | Inhalt |
|---|---|
| [Konzept](docs/konzept.md) | Funktionen, ETS-Applikation, Sicherheit im Betrieb |
| [Firmware](firmware/README.md) | Test-Firmware, KNX-Firmware, Regeln für die Basis; Objekte und Bedienung in [firmware/openknx/README.md](firmware/openknx/README.md) |
| [Hardware](docs/hardware.md) | Blöcke, Triac-Ausgänge, Messung, Wächter, Pinbelegung |
| [Sicherheit](docs/sicherheit.md) | Isolationskoordination, Netzteil, Prüfungen |
| [Fertigung](docs/fertigung.md) | JLCPCB-Bestellung, Bestückung, Inbetriebnahme |
| [Lieferbarkeit](docs/lieferbarkeit.md) | Bauteile, Ersatztypen |
| [Gehäuse](gehaeuse/README.md) | 3D-Druck-Gehäuse, Ansichten, Druckdateien |
| [Offene Punkte](docs/offene-punkte.md) | vor einer Bestellung lesen |
| [Varianten](docs/varianten.md) | weitere Geräte aus diesem Projekt ableiten |
| [Generator](docs/generator.md) | KiCad- und Gehäusedateien aus Python-Skripten erzeugen |
| [Designrichtlinie](common/designrichtlinie.md) · [Controllerfront](common/controllerfront/README.md) | gemeinsame Regeln und Front der Familie |
| [Änderungen](CHANGELOG.md) | Versionsgeschichte |

## Firmware und ETS-Applikation

| | |
|---|---|
| Produkt in der ETS | **Heizungsaktor HZA-12** |
| Applikation | **HZA-12-Heizungsaktor**, Version 0.6 |
| Download | [`HZA-12-Heizungsaktor-0.6.1.zip`](firmware/release/HZA-12-Heizungsaktor-0.6.1.zip) (Firmware + ETS-Daten im OpenKNX-Format) · [`HZA-12-Heizungsaktor-0.6.1.uf2`](firmware/release/HZA-12-Heizungsaktor-0.6.1.uf2) (nur Firmware) |
| Grundlage | OpenKNX **OGM-Common** 1.9.1 und KNX-Stack mit dem eigenen Modul OFM-Heizungsaktor (Kanäle, 1-Wire, Abgleich) und **OFM-ClimateControl** (Raumtemperaturregelung) |
| Objekte | „Art Nummer: Name Objekt“, z. B. „Ventil 3: Bad Stellwert“ · Ventil n ab 100, Raum n (Klimasteuerung) ab 400, Fühler n ab 1000, Tabelle in [firmware/openknx/README.md](firmware/openknx/README.md#kommunikationsobjekte) |

So kommt das Gerät in Betrieb:

1. **knxprod erzeugen:** Paket entpacken, im Ordner `ETS-Applikation` das Skript `Build-knxprod.ps1` ausführen (Windows mit ETS 5/6 und [OpenKNX-Tools](https://github.com/OpenKNX/OpenKNXproducer/releases)), die entstandene `.knxprod` in der ETS importieren.
2. **Firmware aufspielen:** BOOT-Taste der Front halten, USB-C einstecken, die `.uf2` auf das Laufwerk `RPI-RP2` kopieren (oder `USB-Upload-Firmware.ps1`).
3. **In der ETS:** physikalische Adresse programmieren (PROG-Taste), parametrieren, Applikation programmieren.

Details, Aufbau der Quellen und eigenes Übersetzen: [firmware/README.md](firmware/README.md).

## Projektstand

| Teil | Stand |
|---|---|
| Basis (Leistungsteil) | v3.1 an die Universal-Front angepasst, verlegt, Fertigungsdaten in `fertigung/` |
| Controllerfront | gemeinsame Universal-Front, Fertigungsdaten in `common/controllerfront/kicad/front/` |
| Firmware / ETS | KNX-Firmware und Applikation 0.6 gebaut und im Ablauf simuliert; Test-Firmware für die Inbetriebnahme; an Hardware nicht erprobt |
| Gehäuse | Druckdateien (3MF) vorhanden, Anpassung nach dem ersten Muster |
| Offen | Muster, Logikmodul, Firmware-Update über den Bus, siehe [offene Punkte](docs/offene-punkte.md) |

## Aufbau des Repositorys

```
common/       gemeinsame Bausteine der Familie: Controllerfront (KiCad, Fertigung), Designrichtlinie, Werkzeuge
docs/         Dokumentation (Deutsch) und Bilder
firmware/     OpenKNX-Firmware, ETS-Applikation, fertige Pakete in firmware/release/
leistung/     KiCad-Projekt der Basis (Leistungsteil) mit Schaltplan-PDF
fertigung/    Gerber, Bohrdaten, BOM und CPL für JLCPCB
gehaeuse/     3D-Druck-Gehäuse
gen/          Python-Generatoren für Schaltplan, Platine, Fertigung und Gehäuse
lib/          Symbole und Footprints des Projekts
```

`common/` ist in allen Repositories der Familie gleich. Die KiCad-Projekte lassen sich mit **KiCad 7 oder neuer** öffnen; alle Bibliotheken liegen relativ im Repository.

## Gerätefamilie

| Gerät | Kurzbeschreibung | Breite | Repository |
|---|---|---|---|
| Schaltaktor SA-12 | 12 × 16 A (gesamt 120 A), Leistungsmessung je Kanal, Antriebe, Drehstrom | 12 TE | [OPENKNX-Schaltaktor](../../../OPENKNX-Schaltaktor) |
| LED-Dimmer DIM-12 | 12 × 10 A (gesamt 40 A), 12–24 V CV, Strom- und Leistungsmessung, HCL | 6 TE | [OPENKNX-Dimmer](../../../OPENKNX-Dimmer) |
| **Heizungsaktor HZA-12** | 12 × Triac 24/230 V AC, Raumregelung, 1-Wire, Abgleich | 6 TE | dieses Repository |

## Vorbild und Dank

- Funktionsumfang angelehnt an die Heizungsaktoren von MDT
- [OpenKNX](https://github.com/OpenKNX): KNX-Stack, NanoBCU, OpenKNX-Module und [KiCad-Bibliothek](https://github.com/OpenKNX/OpenKNX-KiCad-Lib) – ohne diese Arbeit gäbe es diese Geräte nicht.

## Lizenz

Hardware: **CERN-OHL-S-2.0** · Software und Skripte: **GPL-3.0-or-later** · Einzelheiten in [LICENSE](LICENSE).
