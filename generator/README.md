# Generator

Python-Skripte, aus denen Schaltplan, Layout, Fertigungsdaten und Gehäuse des HZA-12 erzeugt werden. Gesamtablauf: `build.sh` (siehe `docs/03-Varianten.md`).

| Skript | Aufgabe |
|---|---|
| `paths.py` | Pfade relativ zum Repository |
| `design.py` | **Zentrale Quelle**: Bauteile, Netze, Platzierung beider Platinen |
| `fplib.py` | Erzeugt eigene Footprints (WAGO 2601, HV-SOT-223, Sicherung 2410, KNX) |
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
| `housing.py` | OpenSCAD-Gehäuse (schwarz, Schrift als eigener Körper) |
| `render.sh` | Platinenbilder |
