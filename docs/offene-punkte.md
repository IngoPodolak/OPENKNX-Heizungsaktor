# Offene Punkte und Abweichungen

## Abweichungen von der Designrichtlinie (v1.0)
| Regel | Stand v1.0 | Geplant |
|---|---|---|
| Eingänge unten | **Ux/Nx (Ventilspannung) sitzt oben links** neben den Kanälen | v1.1: Ux Ux Nx Nx (4-polig, durchbrückbar) nach unten, Netzspannungsführung auf der Basis neu |
| USB-C | Oben am Buckel unter der Kappenlasche (XIAO-Modul liegt flach) | prüfen, ob für alle Geräte gleich gehalten wird |

## Vor der Bestellung prüfen
1. **WAGO 2601-11xx:** Abstand der Lötstiftreihen zur Einführseite (angenommen 6,0 / 11,0 mm) und Klemmenhöhe mit dem Datenblatt vergleichen; ggf. Footprint in `lib/HZA.pretty` anpassen.
2. **TLP3910-Pinbelegung** (angenommen 1 = Anode, 3 = Kathode, 6 = VO+, 4 = VO−).
3. **HLK-2M05-Höhe** (< 16 mm, sonst Konflikt mit der Gehäuseschulter) und Pin-Lage.
4. **XIAO RP2040:** Der USB-C-Stecker ragt 1,7 mm über die Platinenkante (gewollt, Öffnung im Buckel). Auf der Unterseite des Moduls liegen Testpads – Lötstopplack schützt, trotzdem nicht mit Lötzinn kontaktieren.
5. **Flachbandkabel-Stecker** auf der Basis: Höhe mit Stecker max. ~17 mm (flachen IDC-Stecker oder Kabel direkt löten).
6. Erstinbetriebnahme **nur mit 24 V** am Ux-Eingang und Strombegrenzung; 230 V erst nach Prüfung der Kurzschlussabschaltung.


## Bekannte Kleinigkeiten
- Bestückungsflächen der LED-Paare überlappen leicht (1 mm Abstand zwischen den LEDs, bestückbar).
- Die Footprint-Bibliothek liegt noch im Projekt (`HZA.pretty`); bei weiteren Geräten auslagern.
- Firmware ist noch nicht geschrieben.
