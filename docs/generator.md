# Generator

Python-Skripte, aus denen Schaltplan, Layout, Fertigungsdaten und Gehäuse des HZA-12 erzeugt werden. Gesamtablauf: `build.sh` (siehe `docs/varianten.md`).

| Skript | Aufgabe |
|---|---|
| `paths.py` | Pfade relativ zum Repository |
| `design.py` | **Zentrale Quelle**: Bauteile, Netze, Platzierung beider Platinen |
| `fplib.py` | Erzeugt eigene Footprints (WAGO 2601 und 2604, Sicherungsclip 5 × 20, Optotriac mit Schlitz, Stromwandler mit Lötaugen für den Primärdraht, KNX) |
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
| `abstand.py` | Unabhängige Abstandsmessung (Netz ↔ Schutzkleinspannung 6,4 mm, L/N, Ventile untereinander, gegen N und gegen L) |
| `abgleich.py` | Vergleicht beide Platinen mit `design.py`: Netz an jedem Pad, Footprint, Lage |

**Hinweis (Grundplatine v4.0):** `pcb.py base` erzeugt die Grundplatine mit **allen Netzleitungen fest verlegt** (gesperrt, `base_tracks`) und schreibt die Abstandsregeln (`HZA12_Base.kicad_dru`). `route_base.sh` legt während des Routens Sperrflächen um das Netz (+6,4 mm, `ROUTE_KEEPOUT` in `pcb.py`), verlegt mit Freerouting nur die Schutzkleinspannung, ergänzt fehlende Verbindungen, entfernt die Sperrflächen wieder und füllt die Masseflächen; anschließend `drc.py`, `abstand.py`, `abgleich.py`. Der frühere Stand v3.1 liegt mit seinen Skripten in `archiv/v3.1-6TE/gen/`.

Freerouting (`freerouting.jar`, v1.9) wird nicht mitgeliefert: in `gen/` ablegen oder `FREEROUTING=/pfad/freerouting.jar` setzen; unter Linux ohne Bildschirm mit `xvfb-run`.
