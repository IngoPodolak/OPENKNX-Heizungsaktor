# Varianten ableiten

> Seit 25.12.2026 erzeugt `design.py` die Grundplatine v4.0 (8 TE, Optokoppler). Die Tabelle unten stammt teils noch aus v3.x (Kanalraster, 2601-Klemmen); für v4.0 stehen die Lagen in den Konstanten oben in `base_board()` (`BLOCK_X`, `A_X`, `TRIAC_Y`, `OPTO_Y` …) und die festen Netzleitungen in `pcb.py` → `base_tracks()`.

Alles in diesem Repository wird aus **einer Quelle** erzeugt: `gen/design.py`. Schaltplan, Platine, Stückliste, Bestückungsliste und Gehäuse folgen daraus. Eine Variante entsteht, indem man diese Datei (bzw. eine Kopie) ändert und die Kette in `gen/build.sh` neu durchlaufen lässt.

## Wo was steht
| Was | Datei / Stelle |
|---|---|
| Bauteiltypen (Symbol-Pins, Footprint, LCSC-Nr.) | `design.py` → `pt(...)`-Einträge oben |
| Basisplatine (Leistungsteil, Klemmen, Netzteil, 1-Wire) | `design.py` → `base_board()` – Kanalschleife `for i in range(12)`, Kanalraster `c = 21.0 + 6.6·i` |
| Frontplatine (Controllerfront: RP2040, NanoBCU, RGB-Kette, Tasten, USB-C) | `design.py` → `front_board()`, LED-/Tastenraster `LED_X` |
| Platinenumriss, Schlitze, Sperrflächen, feste 230-V-Leitungen | `pcb.py` → `base_extra()` / `front_extra()` (Kanalraster dort ebenfalls `21.0 + 6.6·i`) |
| Netzklassen und Abstände | `design.py` (Netzklassen HV/FLOAT/Default) + `leistung|front */*.kicad_dru` (6,4-mm-Regel) |
| Eigene Footprints | `fplib.py` → `leistung|front lib/HZA.pretty` |
| Gehäuse | `common/werkzeuge/gehaeuse.py` mit `gehaeuse/gehaeuse.json` (Breite in TE, Klemmengruppen, Beschriftung) |

## Typische Varianten
| Variante | Änderungen |
|---|---|
| **HZA-8 in 4 TE** | Kanalschleife auf 8, Kanalraster enger/Platinenbreite 69 mm, Klemmen 2 × 8-polig (`WAGO_2601-1108` mit `fplib.py` erzeugen), `LED_X` auf 8 Positionen, `W = 72` im Gehäuse |
| **Nur 24 V AC** | Varistor RV1 → kleinerer Typ; Netzteil könnte über Ux (24 V AC) laufen, dann entfallen L/N und der Schlitz am Netzteil |
| **Gleichspannung 24 V DC** | mit Triacs nicht möglich; dafür die MOSFET-Fassung (Branch `v1.2-mosfet`) |
| **Anderes Gerät der Familie** | `front_board()` übernehmen (gleiche Frontplatine), neue `base_board()` schreiben; Steckerbelegung der Richtlinie einhalten |

## Ablauf für eine neue Variante
1. Neuen Zweig anlegen, z. B. `variante/hza-8`.
2. `design.py` anpassen; Referenzen müssen eindeutig bleiben (wird geprüft).
3. `gen/build.sh platinen` – erzeugt die unverdrahteten Platinen (**überschreibt das Layout!**).
4. `gen/build.sh routen` – Freerouting + Nachbesserung + GND-Vernähung + DRC.
5. `gen/build.sh rest` – Schaltplan, Fertigungsdaten, Gehäuse, Bilder.
6. In KiCad öffnen, DRC ansehen, Designrichtlinie (docs/01) abhaken.

> Hinweis: Einige Koordinaten (feste Netzspannungs-Leitungen, Sperrflächen) sind in `pcb.py` noch für 12 Kanäle ausgelegt und müssen bei anderen Kanalzahlen mitgeändert werden.
