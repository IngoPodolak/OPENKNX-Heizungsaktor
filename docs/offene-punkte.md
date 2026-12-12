# Offene Punkte und Abweichungen (v1.1)

## Stand der Designrichtlinie
v1.1 erfüllt die Designrichtlinie (4. Fassung): Eingänge von LS/FI unten (Ux Ux Nx Nx, L L N N), KNX und 1-Wire unten, Abgänge oben, USB-C vorne im Servicefeld der Controllerfront, ein Controller auf der Front.

## Vor der Bestellung prüfen
1. **ISO7762-Pinbelegung** (angenommen 1 VCC1, 2 GND1, 3–6 INA–IND, 7/8 OUTE/OUTF, 9/10 INF/INE, 11–14 OUTD–OUTA, 15 GND2, 16 VCC2) mit dem Datenblatt vergleichen. Der ungenutzte Eingang INF liegt fest auf +5 V.
2. **TLP3910-Pinbelegung** (angenommen 1 = Anode, 3 = Kathode, 6 = VO+, 4 = VO−).
3. **WAGO 2601-11xx:** Abstand der Lötstiftreihen zur Einführseite (angenommen 6,0 / 11,0 mm) und Klemmenhöhe mit dem Datenblatt vergleichen; ggf. Footprint in `lib/HZA.pretty` anpassen.
4. **HLK-2M05 auf der Unterseite:** Modul ist 30 × 16 × 19 mm; unter der Basis sind 19,5 mm bis zum Boden, dazu eine 1-mm-Tasche im Boden – also ca. 1,5 mm Luft. Die Leiterbahnen unter dem Modul sind Kleinspannung bzw. N-Leiter mit Lötstopplack – das Modulgehäuse ist isoliert, trotzdem Sitz prüfen.
5. **Beidseitige Bestückung:** Unterseite (MCP3202, 74LVC1G123, R7, C7, C9) wird bei JLCPCB als zweite Bestückungsseite berechnet, alternativ von Hand löten.
6. **USB-C stehend** (G-Switch GT-USB-7051A): Höhe über der Frontplatine mit dem Gehäuse prüfen (Frontplatine 47,2 mm, Frontdeckel 55,8 mm).
7. **Flachbandkabel X1:** 14-polig, IDC, ca. 45 mm. Die Stecker auf Basis und Front liegen nicht übereinander.
8. **Gehäuse-Prototyp:** Leitereinführung der WAGO 2601 (angenommen 1–10 mm über der Platine), Passung der Klemmenblenden und Tastenkappen, Griff am KNX-Stecker prüfen.
   **Befestigung der Basis:** Die Basis hat keine Schraublöcher mehr; sie liegt im Unterteil auf Randleisten und wird vom Oberteil mit Niederhaltern gehalten. Beim ersten Muster prüfen, ob das reicht.
9. **Enge Stellen auf der Basis:** Die Bestückungsflächen von X1 (2 × 7) und der 1-Wire-Klemme sowie von KNX-Klemme und ISO7762 berühren sich um < 0,7 mm. Mit den echten Bauteilen prüfen (Klemmenkörper ragen ggf. nicht so weit).
10. **ACS724:** Pin 11 bleibt offen, Pin 14 liegt auf GND (laut Datenblatt NC, GND empfohlen).
11. Erstinbetriebnahme **nur mit 24 V** am Ux-Eingang und Strombegrenzung; 230 V erst nach Prüfung der Kurzschlussabschaltung und des Wächters (Front abziehen → alle Kanäle müssen abfallen).

## Änderungen gegenüber v1.0, die beim Prüfen auffallen
- **Kein Ux-Optokoppler mehr.** „Ux fehlt“ wird über den Summenstrom erkannt (Sammelmeldung, nur wenn mindestens ein Kanal eingeschaltet ist).
- MCP3202 Kanal 1 liegt auf GND (frei für spätere Varianten).
- Die Treiber-LEDs der TLP3910 hängen direkt am Konstantstromausgang des TLC5925, Strom über R1 (1,8 kΩ ≈ 10 mA).

## Bekannte Kleinigkeiten
- Bestückungsdruck überlappt an einigen Stellen Pads oder andere Beschriftung (wird beim Belichten abgeschnitten, keine Funktion).
- Die Footprint-Bibliothek liegt noch im Projekt (`lib/HZA.pretty`); bei weiteren Geräten nach `common/` auslagern.
- Firmware ist noch nicht geschrieben.
