# Generator

Python-Skripte, aus denen Schaltplan, Layout, Fertigungsdaten und Gehäuse des HZA-12 erzeugt werden. Gesamtablauf: `build.sh` (siehe `docs/varianten.md`).

| Skript | Aufgabe |
|---|---|
| `paths.py` | Pfade relativ zum Repository |
| `design.py` | **Zentrale Quelle**: Bauteile, Netze, Platzierung beider Platinen |
| `fplib.py` | Erzeugt eigene Footprints (WAGO 2601, Sicherung 2410, KNX, SOIC-16W mit 8 mm Padabstand) |
| `pcb.py` | Baut die KiCad-Platinen inkl. Umriss, Schlitze, Sperrflächen, feste Netzspannungsleitungen |
| `ses_import.py` | Übernimmt ein Freerouting-Ergebnis (.ses) ohne KiCad-Oberfläche |
| `autoroute.py`, `router.c` | Eigener Router (Ergänzung fehlender Verbindungen) |
| `fixup.py` | Reißt Bereiche um fehlende Verbindungen auf und routet neu |
| `pfroute.py`, `pf.c` | Alternativer PathFinder-Router (Experimente) |
| `finish.py` | Kupferflächen füllen |
| `stitch.py` | GND-Inseln mit Durchkontaktierungen anbinden |
| `drc.py` | DRC-Bericht + Zusammenfassung |
| `sch.py` | Schaltpläne aus `design.py` erzeugen und mit der Platine verknüpfen |
| `fab.py` | Gerber, Bohrdaten, BOM/CPL für JLCPCB |
| `../common/werkzeuge/gehaeuse.py` | gemeinsames OpenSCAD-Gehäuse der Familie (siehe `gehaeuse/README.md`) |
| `render.sh` | Platinenbilder |
| `route_base.sh`, `route_front.sh` | Komplettlauf je Platine: Freerouting → Restverbindungen → Zonen → Vernähung → DRC |
| `fr_continue.sh` | Freerouting auf einer fast fertigen Platine fortsetzen (bestehende Bahnen bleiben) |
| `ripnet.py` | Alle nicht gesperrten Bahnen einzelner Netze entfernen (zum Neu-Routen) |
| `dangling.py` | Lose Leiterbahnenden entfernen (ein Durchgang je Aufruf) |
| `gndgraph.py` | Diagnose: findet getrennte Teile eines Netzes (Pads, Bahnen, Zonenstücke) |
| `abstand.py` | Unabhängige Abstandsmessung (KNX-Insel, L/N, Nx/Abgänge, Ux ↔ Nx, Bahnbreiten) |
| `abgleich.py` | Vergleicht beide Platinen mit `design.py`: Netz an jedem Pad, Footprint, Lage |

**Hinweis:** `pcb.py base` erzeugt die Grundplatine mit allen fest verlegten Leitungen (gesperrt): Laststrompfade, Zündleitungen, Messabgriffe und die KNX-Insel (`base_tracks`, `base_island_tracks`). `route_base.sh` verlegt danach nur noch die Logik; anschließend `dangling.py`, `finish.py`, `drc.py`, `abstand.py`, `abgleich.py`. Die Grundplatine v2.0 ist damit vollständig aus dem Generator reproduzierbar (bis auf die Lage einzelner Autorouter-Bahnen).

Freerouting (`freerouting.jar`, v1.9) wird nicht mitgeliefert: in `gen/` ablegen oder `FREEROUTING=/pfad/freerouting.jar` setzen; unter Linux ohne Bildschirm mit `xvfb-run`.
