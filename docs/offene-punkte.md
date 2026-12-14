# Offene Punkte und Abweichungen (v2.0)

## Stand der Designrichtlinie
v2.0 erfüllt die Designrichtlinie (4. Fassung): Eingänge von LS/FI unten (Ux Ux Nx Nx, L L N N), KNX und 1-Wire unten, Abgänge oben, USB-C vorne im Servicefeld der Controllerfront, ein Controller auf der Front.

## Vor der Bestellung prüfen
1. **Gehäusebauform der Bausteine beim Bestellen:** BT137S-600**D** (DPAK, das „D“ steht für 5 mA Zündstrom), ISO7762**FDW**R (breites SOIC-16, mit „F“), SN74LVC1G123**DCT**R (SM8, 0,65 mm Raster – nicht DCU), MCP3202-CI/**MS**, MCP6002-I/**SN** (SOIC-8). Andere Bauformen passen nicht auf die Platine.
2. **Sicherung F1: TR5 4 A flink** (Littelfuse 370), nicht träge.
3. **WAGO 2601-11xx:** Abstand der Lötstiftreihen zur Einführseite (angenommen 6,0 / 11,0 mm) und Klemmenhöhe mit dem Datenblatt vergleichen; ggf. Footprint in `lib/HZA.pretty` anpassen.
4. **HLK-2M05 auf der Unterseite:** Modul ist 30 × 16 × 19 mm; unter der Basis sind 19,5 mm bis zum Boden, dazu eine 1-mm-Tasche im Boden – also ca. 1,5 mm Luft. Sitz prüfen. Das Modul hat keine eigene Zulassung; wer Wert darauf legt, kann ein Mean Well IRM-02-5 vorsehen (andere Anschlusslage → Footprint ändern).
5. **KNX-Klemme und C9:** Der Stützkondensator C9 sitzt 0,3 mm neben der Kontur der KNX-Klemme. Mit dem echten Stecker prüfen.
6. **USB-C stehend** (G-Switch GT-USB-7051A): Höhe über der Frontplatine mit dem Gehäuse prüfen (Frontplatine 47,2 mm, Frontdeckel 55,8 mm).
7. **X1 direkt gesteckt (v3.0):** Lage der Stiftleiste auf der Basis gegen die Buchse der Universal-Front prüfen (Pin 1 oben links, x 2,83 / y 47,1 mm).
8. **NanoBCU:** Ausführung mit **5 V an VCC2** bestellen und so stecken, dass sie zur Gerätemitte zeigt (nicht über die 1-Wire-Klemme).
9. **Gehäuse-Prototyp:** Leitereinführung der WAGO 2601 (angenommen 1–10 mm über der Platine), Passung der Klemmenblenden und Tastenkappen, Griff am KNX-Stecker prüfen.
   **Befestigung der Basis:** Die Basis hat keine Schraublöcher; sie liegt im Unterteil auf Randleisten und wird vom Oberteil mit Niederhaltern gehalten. Beim ersten Muster prüfen, ob das reicht.
10. **Frontplatine:** wird beidseitig bestückt (festgelegt 12.12.2026) – fünf Stützkondensatoren (C42–C44, C48, C49) liegen unter dem RP2040, oben ist dort kein Platz.

## Erstinbetriebnahme (Reihenfolge)
Die Grundplatine liegt im Betrieb auf Ux-Potential – erst `sicherheit.md` lesen.
1. Front allein am KNX-Bus: 3,3 V, USB, Programmierung, Lichtpunkte, Taster.
2. Basis allein an 230 V (L/N), **Ux noch nicht angeschlossen**: zwischen +5 V und GND 4,9–5,2 V messen. In diesem Zustand ist die Basis nur über das Netzteil versorgt und potentialfrei.
3. Front und Basis verbinden, **Ux = 24 V AC aus einem Klingel- oder Halogentrafo**: jeden Kanal mit Last schalten (z. B. 24-V-Antrieb oder Glühlampe), Summenstrom in beiden Bereichen lesen, Nullpunkt prüfen.
4. Wächter: Firmware anhalten bzw. Front abziehen → alle Kanäle fallen nach ca. 0,5 s ab, IRQ geht auf high.
5. Überstrom bei 24 V AC: Last über 2,5 A an einem Kanal → Firmware muss abschalten.
6. Erst danach Ux = 230 V, zuerst mit einem Antrieb. Prüfen, dass ein einzelner 230-V-Antrieb sauber ein- und ausschaltet (kleiner Laststrom).

## Stand der Prüfung (Grundplatine v2.1, Front v2.0, 12.12.2026)
Nach dem Wechsel von U6 auf SOIC-8 wurde die Grundplatine neu verlegt; alle unten genannten Prüfungen wurden wiederholt (gleiche Ergebnisse, kleinster Abstand Nx zur Logik jetzt 1,52 mm bei Soll 1,5 mm).

- KiCad-Regelprüfung ohne Fehler, alle Netze verbunden, jedes Pad stimmt mit `design.py` überein (`gen/abgleich.py`).
- Abstände nachgemessen (`gen/abstand.py`): KNX-Insel 8,0 mm, L/N 7,25 mm, Nx/Abgänge 1,6 mm.
- Pinbelegungen gegen Datenblätter geprüft: ISO7762, BT137S (1 = T1, 2/Fahne = T2, 3 = Gate), TLC5925, MCP3202, MCP6002, 74LVC1G123, HLK-2M05.
- Nicht geprüft, weil kein Muster existiert: Erwärmung, Störfestigkeit (Burst/Surge), Verhalten der Triacs bei Netzstörungen. Der BT137S-600D ist sehr empfindlich (dV/dt 5 V/µs); ein Fehlzünden schaltet einen Antrieb höchstens für eine Halbwelle ein und ist bei thermischen Antrieben ohne Wirkung. Zeigt das Muster Störungen, kann je Kanal ein RC-Glied (100 Ω + 10 nF X2) nachgerüstet oder der unempfindlichere ACST410-8B bestückt werden (gleiche Bauform, Anschlussfolge vorher prüfen).
- Varistor 10D431K begrenzt auf ca. 710 V, die Triacs sperren 600 V. Bei einer Überspannung zündet der Triac kurz durch (ungefährlich, der Antrieb begrenzt den Strom).

## Änderungen, die beim Prüfen auffallen
- **Nur noch Wechselspannung an Ux** (24 V AC oder 230 V AC).
- Keine Kurzschlussabschaltung je Kanal mehr; Schutz über flinke Sicherung und Firmware.
- MCP3202 nutzt beide Eingänge (Strom fein/grob).
- Mit angestecktem USB ist der KNX-Bus mit dem PC verbunden (wie bei allen OpenKNX-Geräten) – USB nur zum Einrichten.

## Bekannte Kleinigkeiten
- Bestückungsdruck überlappt an einigen Stellen Pads oder andere Beschriftung (wird beim Belichten abgeschnitten, keine Funktion).
- Die Footprint-Bibliothek liegt noch im Projekt (`lib/HZA.pretty`); bei weiteren Geräten nach `common/` auslagern.
- Firmware ist noch nicht geschrieben.
