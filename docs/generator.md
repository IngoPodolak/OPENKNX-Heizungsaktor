# Generator

Python-Skripte, aus denen Schaltplan, Layout, Fertigungsdaten und Gehäuse des HZA-12 erzeugt werden. Gesamtablauf: `build.sh` (siehe `docs/varianten.md`).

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
| `route_base.sh`, `route_front.sh` | Komplettlauf je Platine: Freerouting → Restverbindungen → Zonen → Vernähung → DRC |
| `fr_continue.sh` | Freerouting auf einer fast fertigen Platine fortsetzen (bestehende Bahnen bleiben) |
| `ripnet.py` | Alle nicht gesperrten Bahnen einzelner Netze entfernen (zum Neu-Routen) |
| `dangling.py` | Lose Leiterbahnenden entfernen (ein Durchgang je Aufruf) |
| `gndgraph.py` | Diagnose: findet getrennte Teile eines Netzes (Pads, Bahnen, Zonenstücke) |

**Hinweis:** `pcb.py` erzeugt nur die Ausgangsplatine. Einige Verbindungen auf der Basis (ACS724-Umgebung, Wächter, N-Leiter zum Netzteil, GND-Bahn vom Messwandler zur Ecke) wurden danach von Hand gelegt und sind **gesperrt** (locked); bei einem kompletten Neuaufbau müssen sie wieder ergänzt werden. Die fertigen `.kicad_pcb` sind deshalb die maßgebliche Quelle für das Layout, `design.py` für Bauteile, Netze und Platzierung.

Freerouting (`freerouting.jar`, v1.9) wird nicht mitgeliefert: in `gen/` ablegen oder `FREEROUTING=/pfad/freerouting.jar` setzen; unter Linux ohne Bildschirm mit `xvfb-run`.
