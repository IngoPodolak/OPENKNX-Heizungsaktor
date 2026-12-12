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
| `kanalkopie.py` | Kopiert die Steuerleitungen von Kanal 1 und 2 auf alle Kanäle gleicher Bauform |
| `abstand.py` | Unabhängige Abstandsmessung (Netz ↔ Kleinspannung, L/N ↔ Ux, KNX ↔ Basis, Kanal ↔ Kanal, Bahnbreiten); `abstand.py <pcb> hv 1.5` listet alle Paare mit voller Spannung unter 1,5 mm |
| `abgleich.py` | Vergleicht beide Platinen mit `design.py`: Netz an jedem Pad, Footprint, Lage |

**Hinweis:** `pcb.py` erzeugt die Ausgangsplatine mit allen fest verlegten Leitungen (gesperrt): Laststrompfade (`base_supply_tracks`, `base_power_tracks`), Gate-Leitungen der Bauform B (`base_ctrl_tracks`), KNX-Insel (`base_island_tracks`) und Wächter (`base_wd_tracks`). Der Autorouter legt nur die dünnen Steuerleitungen; danach `kanalkopie.py`, `finish.py`, `stitch.py`, `drc.py`, `abstand.py`, `abgleich.py`. Einzelne Nacharbeiten von Hand (N-Leiter zum Netzteil, GND-Bahn vom Messwandler, kupferfreie Tasche neben dem Wächter) stehen nur in der Platine. Die fertigen `.kicad_pcb` sind deshalb die maßgebliche Quelle für das Layout, `design.py` für Bauteile, Netze und Platzierung.

Freerouting (`freerouting.jar`, v1.9) wird nicht mitgeliefert: in `gen/` ablegen oder `FREEROUTING=/pfad/freerouting.jar` setzen; unter Linux ohne Bildschirm mit `xvfb-run`.
