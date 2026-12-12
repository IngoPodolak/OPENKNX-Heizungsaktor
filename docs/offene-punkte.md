# Offene Punkte und Abweichungen (v1.2)

## Stand der Designrichtlinie
v1.2 erfüllt die Designrichtlinie (4. Fassung): Eingänge von LS/FI unten (Ux Ux Nx Nx, L L N N), KNX und 1-Wire unten, Abgänge oben, USB-C vorne im Servicefeld der Controllerfront, ein Controller auf der Front.

## Vor der Bestellung prüfen
1. **Gehäusebauform der Bausteine beim Bestellen:** ISO7762**DW**R (breites SOIC-16, ohne „F“), SN74LVC1G123**DCT**R (SM8, 0,65 mm Raster – nicht DCU), MCP3202-CI/**MS**, TLP3910 im **SO6L**, ACS724KMATR-12AB (SOIC-16W). Andere Bauformen passen nicht auf die Platine.
2. **ABS10:** Die Lage von + und − ist nicht bei allen Herstellern gleich. Datenblatt des gelieferten Typs mit dem Footprint vergleichen (Pin 1/2 = Wechselspannung, 3 = +, 4 = −).
3. **WAGO 2601-11xx:** Abstand der Lötstiftreihen zur Einführseite (angenommen 6,0 / 11,0 mm) und Klemmenhöhe mit dem Datenblatt vergleichen; ggf. Footprint in `lib/HZA.pretty` anpassen.
4. **HLK-2M05 auf der Unterseite:** Modul ist 30 × 16 × 19 mm; unter der Basis sind 19,5 mm bis zum Boden, dazu eine 1-mm-Tasche im Boden – also ca. 1,5 mm Luft. R7 sitzt 1,4 mm neben dem Modul. Sitz prüfen. Das Modul hat keine eigene Zulassung; wer Wert darauf legt, kann ein Mean Well IRM-02-5 vorsehen (andere Anschlusslage → Footprint ändern).
5. **Beidseitige Bestückung:** Unterseite (MCP3202, 74LVC1G123, R7, C7, C9, U4, R6) wird bei JLCPCB als zweite Bestückungsseite berechnet, alternativ von Hand löten. C7 liegt eng zwischen MCP3202 und Wächter (0,2 mm Pad-Abstand).
6. **USB-C stehend** (G-Switch GT-USB-7051A): Höhe über der Frontplatine mit dem Gehäuse prüfen (Frontplatine 47,2 mm, Frontdeckel 55,8 mm).
7. **Flachbandkabel X1:** 14-polig, IDC, ca. 45 mm. Die Stecker auf Basis und Front liegen nicht übereinander; Pin 1 auf beiden Seiten gleich stecken.
8. **NanoBCU:** Ausführung mit **5 V an VCC2** bestellen und so stecken, dass sie zur Gerätemitte zeigt (nicht über die 1-Wire-Klemme).
9. **Gehäuse-Prototyp:** Leitereinführung der WAGO 2601 (angenommen 1–10 mm über der Platine), Passung der Klemmenblenden und Tastenkappen, Griff am KNX-Stecker prüfen.
   **Befestigung der Basis:** Die Basis hat keine Schraublöcher mehr; sie liegt im Unterteil auf Randleisten und wird vom Oberteil mit Niederhaltern gehalten. Beim ersten Muster prüfen, ob das reicht.
10. **Enge Stellen auf der Basis:** Die Bestückungsflächen von X1 (2 × 7) und der 1-Wire-Klemme sowie von KNX-Klemme und ISO7762 berühren sich um < 0,7 mm. Mit den echten Bauteilen prüfen (Klemmenkörper ragen ggf. nicht so weit).
11. **ACS724:** Pin 11 bleibt offen, Pin 14 liegt auf GND (laut Datenblatt NC, GND empfohlen). Der Strom fließt von Pin 5–8 nach Pin 1–4, das Vorzeichen spielt bei Wechselstrom keine Rolle (Firmware bildet den Effektivwert).

## Erstinbetriebnahme (Reihenfolge)
1. Front allein am KNX-Bus: 3,3 V, USB, Programmierung, Lichtpunkte, Taster.
2. Basis allein an 230 V (L/N): +5 V messen (4,9–5,2 V).
3. Front und Basis verbinden, **Ux = 24 V aus einem strombegrenzten Netzteil** (0,5 A): jeden Kanal mit Last schalten, Summenstrom lesen.
4. Kurzschluss an einem Kanal (bei 24 V, Netzteil auf 3 A): Kanal muss abschalten und erst nach Aus/Ein wiederkommen.
5. Wächter: Flachbandkabel abziehen bzw. Firmware anhalten → alle Kanäle fallen nach ca. 0,5 s ab, IRQ geht auf high.
6. Erst danach Ux = 230 V, zuerst mit einem Antrieb.

## Ergebnis der Durchsicht v1.2 (12.12.2026)
In v1.1 gefunden und behoben – jeder dieser Punkte hätte das Muster gestört:
- ISO7762 war mit falscher Pinbelegung angeschlossen (Masse und Kanäle vertauscht) → nach Datenblatt neu verdrahtet.
- Wächter 74LVC1G123DCT hatte den Footprint SOT-23-8 (zu schmal) → SSOP-8 2,95 × 2,8 mm, neu platziert.
- Wächter-Pin 4 (GND) und die Leitungen LATCH und /OE-Rückmeldung zwischen Isolator und X1 waren nicht verbunden.
- Der Laststrom von Kanal 6 lief über eine 0,18 mm breite, ca. 80 mm lange Bahn; andere Kanäle über 0,3 mm → alle Laststrompfade fest und breit verlegt.
- Ux/Nx-Zuleitung nur 0,5/0,8 mm für 4 A, einzelne Durchkontaktierungen im Strompfad → 1,0–1,6 mm, vier Durchkontaktierungen, Stromsensor ohne Lagenwechsel.
- Abstand zwischen Nachbarkanälen stellenweise 0,26 mm bei 230 V → Sperrstreifen, jetzt mindestens 0,85 mm.
- Ux-Zuleitung und Nx liefen vor der Sicherung 30 mm lang mit 0,85 mm Abstand nebeneinander → 2,5 mm (Engstelle 1,5 mm).
- Die Schottky-Diode hinter dem Netzteil ließ nur ca. 4,6 V übrig (ACS724 braucht 4,5 V) → Ferritperle.
- Shunt 0,47 Ω löste schon bei 1,3 A Spitze aus (zwei 230-V-Antriebe beim Einschalten) → 0,22 Ω.

Bleibt, wie es ist (bewusst):
- Innerhalb eines Kanals liegen hinter Sicherung und Varistor 0,85–1,0 mm zwischen Leitern mit voller Spannung (Gleichrichter-Plus gegen Gate/Minus). Das ist Funktionsisolierung unter Lötstopplack und durch das SOT-223/ABS-Raster vorgegeben.
- Varistor 10D431K begrenzt auf ca. 710 V, der MOSFET hat 600 V. Bei gesperrtem Kanal begrenzt der Antrieb selbst den Stoßstrom; die MOSFETs sind avalanchefest. Beim Muster mit Burst/Surge nicht geprüft.
- Mit angestecktem USB ist der KNX-Bus mit dem PC verbunden (wie bei allen OpenKNX-Geräten) – USB nur zum Einrichten.

## Änderungen gegenüber v1.0, die beim Prüfen auffallen
- **Kein Ux-Optokoppler mehr.** „Ux fehlt“ wird über den Summenstrom erkannt (Sammelmeldung, nur wenn mindestens ein Kanal eingeschaltet ist).
- MCP3202 Kanal 1 liegt auf GND (frei für spätere Varianten).
- Die Treiber-LEDs der TLP3910 hängen direkt am Konstantstromausgang des TLC5925, Strom über R1 (1,8 kΩ ≈ 12 mA).

## Bekannte Kleinigkeiten
- Bestückungsdruck überlappt an einigen Stellen Pads oder andere Beschriftung (wird beim Belichten abgeschnitten, keine Funktion).
- Die Footprint-Bibliothek liegt noch im Projekt (`lib/HZA.pretty`); bei weiteren Geräten nach `common/` auslagern.
- Firmware ist noch nicht geschrieben.
