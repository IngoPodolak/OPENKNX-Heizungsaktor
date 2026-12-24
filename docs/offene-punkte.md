# Offene Punkte und Abweichungen (Grundplatine v3.1, Universal-Front v1.1)

## Stand der Designrichtlinie
v3.0 erfüllt die Designrichtlinie (4. Fassung): Eingänge von LS/FI unten (L L N N, Ux Ux Nx Nx), KNX und 1-Wire unten, Abgänge oben, USB-C vorne im Servicefeld der Controllerfront, ein Controller auf der Front.

## Vor der Bestellung prüfen
1. **Gehäusebauform der Bausteine beim Bestellen:** BT137S-600**E** (DPAK, 10 mA Zündstrom), CA-IS3762**LW** (breites SOIC-16, Ruhepegel low), 74LVC1G123**DP**,125 (Nexperia, TSSOP-8 SOT505-2, 0,65 mm Raster – nicht DC/DCU, nicht SOT505-1), MCP3202-CI/**SN** (SOIC-8), MCP6002-I/**SN** (SOIC-8). Andere Bauformen passen nicht auf die Platine.
2. **Sicherung F1: TR5 4 A flink** (Littelfuse 370), nicht träge.
3. **WAGO 2601-11xx:** Abstand der Lötstiftreihen zur Einführseite (angenommen 6,0 / 11,0 mm) und Klemmenhöhe mit dem Datenblatt vergleichen; ggf. Footprint in `lib/HZA.pretty` anpassen.
4. **HLK-2M05 auf der Unterseite:** Modul ist 30 × 16 × 19 mm; unter der Basis sind 20 mm bis zum Boden – also 1 mm Luft. Seit v3.1 liegt es neben der Hutschiene (am Gehäusemodell nachgerechnet); vorher stieß es dagegen. Sitz prüfen. Das Modul hat keine eigene Zulassung; wer Wert darauf legt, kann ein Mean Well IRM-02-5 vorsehen (andere Anschlusslage → Footprint ändern).
5. **KNX-Klemme (seit 14.12.2026 um 90° gedreht):** Pole nebeneinander wie beim Original (rot + rechts, schwarz − links, Leitung von unten); dafür ist die 1-Wire-Klemme 1,2 mm nach links gerückt und die KNX-Insel neu verdrahtet. Der Steckerkörper endet 0,6 mm vor den Anschlüssen des Isolators U5 (Bestückungsumrisse überlappen sich am Rand). Mit dem echten Stecker prüfen.
6. **USB-C stehend** (G-Switch GT-USB-7051A, 10,5 mm): Höhe über der Frontplatine mit dem Gehäuse prüfen; in der JLC-Vorschau die Drehung der Buchse ansehen (eigenes Lötbild).
7. **X1 direkt gesteckt:** Lage und Belegung sind geprüft (Stift 1 auf Stift 1, alle 14 Signale gleich). Die Basis braucht eine Stiftleiste mit **langen Stiften** (z. B. PZ254V-22-14-A70-2600, C56446369, Stiftende 23 mm), weil zwischen den Platinen 24 mm liegen und die Buchse 8,5 mm hoch ist.
8. **NanoBCU:** Ausführung mit **5 V an VCC2**. Sie wird mit einer **geraden** Stiftleiste auf die Rückseite der Front gelötet: Modul parallel zur Front, etwa 6 mm Abstand, die Stifte auf der Modulseite danach bündig kürzen. Das Lötbild ist unverändert das der OpenKNX-KiCad-Bibliothek (`NanoBCU_Soldered`); auf der Rückseite der Front stehen die Namen KNX, GND, Save, Rx, Tx, 3V3, Vcc2. Stift KNX gehört ins eckige Lötauge, das Modul liegt im aufgedruckten Rahmen (zur Unterkante der Front). Liegt es andersherum, ist die Reihenfolge gespiegelt – vor dem Löten die Beschriftung des Moduls mit der der Platine vergleichen.
9. **Gehäuse-Prototyp** (gemeinsames Gehäuse, `gehaeuse/README.md`): Rastarme von Kappe und Blenden, Riegel an der Hutschiene, Länge der Tasten (Taster 1,5 mm hoch), Schlitz zum Abhebeln des KNX-Steckers.
   **Befestigung der Basis:** Die Basis hat keine Schraublöcher; sie liegt im Unterteil auf Randleisten und wird von den Klemmenblenden gehalten. Beim ersten Muster prüfen, ob das reicht.
10. **Frontplatine:** 4 Lagen, beidseitig bestückt; Daten und Hinweise in `common/controllerfront/kicad/`.

## Erstinbetriebnahme (Reihenfolge)
Die Grundplatine liegt im Betrieb auf Ux-Potential – erst `sicherheit.md` lesen.
1. Front allein am KNX-Bus: 3,3 V, USB, Programmierung, Lichtpunkte, Taster.
2. Basis allein an 230 V (L/N), **Ux noch nicht angeschlossen**: zwischen +5 V und GND 4,9–5,2 V messen. In diesem Zustand ist die Basis nur über das Netzteil versorgt und potentialfrei.
3. Front und Basis verbinden, **Ux = 24 V AC aus einem Trenntransformator** (Sicherheitstransformator nach EN 61558-2-6, z. B. Klingeltrafo): jeden Kanal mit Last schalten (z. B. 24-V-Antrieb oder Glühlampe), Summenstrom in beiden Bereichen lesen, Nullpunkt prüfen.
4. Wächter: Firmware anhalten bzw. Front abziehen → alle Kanäle fallen nach ca. 0,5 s ab, IRQ geht auf high. Ohne 230 V an der Basis bleibt IRQ dagegen low (ISO7762F); das erkennt die Firmware am Messwandler (NETZ rot, Störung Grundplatine).
5. Überstrom bei 24 V AC: Last über 2,5 A an einem Kanal → Firmware muss abschalten.
6. Erst danach Ux = 230 V, zuerst mit einem Antrieb. Prüfen, dass ein einzelner 230-V-Antrieb sauber ein- und ausschaltet (kleiner Laststrom).

## Stand der Prüfung (Grundplatine v3.0, Universal-Front v1.0, 14.12.2026)
- KiCad-Regelprüfung beider Platinen ohne Abstandsfehler, alle Netze verbunden; jedes Pad der Grundplatine stimmt mit `design.py` überein (`gen/abgleich.py`).
- Abstände nachgemessen (`gen/abstand.py`): KNX-Insel 8,0 mm, L/N 6,05 mm (Soll 6 mm), Nx/Abgänge 1,5–1,6 mm.
- Front: Netze aller Bausteine gegen die Datenblätter (RP2040, Flash, Regler, Dioden, DS2484, 74HC165, Pegelwandler, USB-Schutz), LED-Kette NETZ, HAND, Kanal 1–12, Tasterkette HAND, Kanal 1–12, NanoBCU Rx/Tx gekreuzt.
- Firmware: Erkennung „Basis ohne Netz“ und Kurzschlussschutz am PC geprüft (`firmware/openknx/test/sim/sim_messwandler`).
- Pinbelegungen gegen Datenblätter geprüft: ISO7762, BT137S (1 = T1, 2/Fahne = T2, 3 = Gate), TLC5925, MCP3202, MCP6002, 74LVC1G123, HLK-2M05.
- Nicht geprüft, weil kein Muster existiert: Erwärmung, Störfestigkeit (Burst/Surge), Verhalten der Triacs bei Netzstörungen. Der BT137S-600E (seit 22.12.2026) ist unempfindlicher als der frühere 600D; ein Fehlzünden schaltet einen Antrieb höchstens für eine Halbwelle ein und ist bei thermischen Antrieben ohne Wirkung. Zeigt das Muster Störungen, kann je Kanal ein RC-Glied (100 Ω + 10 nF X2) nachgerüstet oder der unempfindlichere ACST410-8B bestückt werden (gleiche Bauform, Anschlussfolge vorher prüfen).
- Varistor 10D431K begrenzt auf ca. 710 V, die Triacs sperren 600 V. Bei einer Überspannung zündet der Triac kurz durch (ungefährlich, der Antrieb begrenzt den Strom).

## Änderungen, die beim Prüfen auffallen
- **Nur noch Wechselspannung an Ux** (24 V AC oder 230 V AC).
- Keine Kurzschlussabschaltung je Kanal mehr; Schutz über flinke Sicherung und Firmware.
- MCP3202 nutzt beide Eingänge (Strom fein/grob).
- Mit angestecktem USB ist der KNX-Bus mit dem PC verbunden (wie bei allen OpenKNX-Geräten) – USB nur zum Einrichten.

## Bekannte Kleinigkeiten
- Bestückungsdruck überlappt an einigen Stellen Pads oder andere Beschriftung (wird beim Belichten abgeschnitten, keine Funktion).
- Die Footprint-Bibliothek liegt noch im Projekt (`lib/HZA.pretty`); bei weiteren Geräten nach `common/` auslagern.
- Firmware 0.6 ist gebaut und simuliert, aber noch nie auf dem Gerät gelaufen.
