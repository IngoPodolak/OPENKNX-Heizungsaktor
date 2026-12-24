# Archiv: Grundplatine v3.1 (6 TE, Triac auf Ux-Potential)

> **Nicht mehr aktuell.** Abgelöst am 24.12.2026 durch die Grundplatine **v4.0 (8 TE)**. Dieser Ordner bleibt im Repository, falls der Entwurf später wieder aufgegriffen wird.

## Was dieser Entwurf war
- 6 TE, 12 Kanäle, WAGO 2601 im Raster 3,5 mm (oben 12 × Ventil + N, unten Ux Ux Nx Nx und L L N N).
- Eigenes Netzteil HLK-2M05 aus 230 V. Die gesamte Logik der Basis (TLC5925, Messverstärker, MCP3202, Wächter) liegt auf dem Potential der Ventilspannung Ux.
- Trennung zur KNX-Seite über den Digitalisolator CA-IS3762LW (ISO7762).
- Triacs BT137S-600E, Zündstrom direkt aus dem TLC5925, Strommessung über 50-mΩ-Messwiderstand.

## Warum abgelöst
- Die Klemmen im Raster 3,5 mm halten nur 2,5 kV Stoßspannung aus. Für 230 V (Überspannungskategorie III) sind 4 kV und 3 mm Luftstrecke nötig.
- Das Netzteil, der Isolator und die Messung auf Netzpotenzial machen das Gerät teuer und aufwendig.
- Der Nachfolger v4.0 (8 TE) wird wie MDT und Gira nur über den Bus versorgt. Er hat Optokoppler je Kanal, WAGO 2604 im Raster 5 mm, ein eigenes N je Ausgang und einen Stromwandler.

## Inhalt
| Ordner | Inhalt |
|---|---|
| `leistung/` | KiCad-Platine, Schaltplan, Regeln, Schaltplan als PDF |
| `gen/` | Generator-Skripte dieses Standes (`design.py`, `pcb.py`, `fplib.py`, `abstand.py`, `route_base.sh`) |
| `fertigung/` | Gerber, BOM, CPL und Bestellanleitung (nicht bestellt) |
| `gehaeuse/` | Gehäuse-Beschreibung (6 TE) |
| `docs/` | Hardware-, Sicherheits- und Konzeptbeschreibung, offene Punkte und Platinenbilder |

Den vollständigen Stand mit allen Skripten und der passenden Firmware (0.6.x) enthält der Commit `423b1ec` im Zweig `main`.

## Wiederaufnehmen
1. Ab Commit `423b1ec` einen eigenen Zweig anlegen. Dort laufen `gen/build.sh` und die Firmware 0.6.x ohne Änderungen.
2. Die offenen Punkte stehen in `docs/offene-punkte.md`. Am wichtigsten: 230 V nur mit Klemmen ab 4 kV (Raster 5 mm), also breiter als 6 TE, oder nur 24 V AC.
