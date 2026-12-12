# Varianten ableiten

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
| Gehäuse | `housing.py` (Breite `W`, Buckel, Klemmenschlitze aus `gehaeuse/klemmen.json`) |

## Typische Varianten
| Variante | Änderungen |
|---|---|
| **HZA-8 in 4 TE** | Kanalschleife auf 8, Kanalraster enger/Platinenbreite 69 mm, Klemmen 2 × 8-polig (`WAGO_2601-1108` mit `fplib.py` erzeugen), `LED_X` auf 8 Positionen, `W = 72` im Gehäuse |
| **Nur 24 V (SELV)** | Isolationsregel/Schlitze entfallen, MOSFET 100 V statt 600 V, Varistor RV1 → TVS; Netzteil kann über Ux (24 V) laufen |
| **Mit Stromsensor je Kanal** | Shunt-Spannung je Kanal über Optokoppler/ADC – mehr Platz nötig (eher 8 Kanäle in 6 TE) |
| **Anderes Gerät der Familie** | `front_board()` übernehmen (gleiche Frontplatine), neue `base_board()` schreiben; Steckerbelegung der Richtlinie einhalten |

## Ablauf für eine neue Variante
1. Neuen Zweig anlegen, z. B. `variante/hza-8`.
2. `design.py` anpassen; Referenzen müssen eindeutig bleiben (wird geprüft).
3. `gen/build.sh platinen` – erzeugt die unverdrahteten Platinen (**überschreibt das Layout!**).
4. `gen/build.sh routen` – Freerouting + Nachbesserung + GND-Vernähung + DRC.
5. `gen/build.sh rest` – Schaltplan, Fertigungsdaten, Gehäuse, Bilder.
6. In KiCad öffnen, DRC ansehen, Designrichtlinie (docs/01) abhaken.

> Hinweis: Einige Koordinaten (feste Netzspannungs-Leitungen, Sperrflächen) sind in `pcb.py` noch für 12 Kanäle ausgelegt und müssen bei anderen Kanalzahlen mitgeändert werden.
