# Sicherheit

> **Warnung:** Die 24-V-Ventilklemmen (Ux/Nx und die Abgänge) **immer wie 230 V behandeln**. Das Netzteil HLK-2M05 trennt nach Datenblatt nur mit 3 kV und hat keine Sicherheitszulassung, die wir gefunden haben; die Lastseite ist deshalb auch bei 24-V-Antrieben **keine** Schutzkleinspannung. Den **ersten Prototyp nur mit 24 V aus einem Trenntransformator** an Ux betreiben.


- 230-V-Gerät: Aufbau, Prüfung und Einbau nur durch eine Elektrofachkraft. Prototyp ohne Zulassung.
- **Die ganze Grundplatine liegt auf Ux-Potential** – auch die Logik (TLC5925, Messwandler, Wächter, 5-V-Schiene). Nichts auf der Grundplatine im Betrieb berühren oder mit einem geerdeten Messgerät (Oszilloskop, USB-Logikanalysator) antasten. Zum Messen Ux aus einem Trenntransformator oder mit 24 V AC speisen.
- Berührbar und Schutzkleinspannung sind nur: KNX-Klemme, 1-Wire-Klemme, Stecker X1 (direkt gesteckt), die ganze Frontplatine mit USB.
- Trennung Ux/Basis ↔ KNX/Front: verstärkte Isolierung durch den ISO7762F (breites SOIC-16), auf der Platine **8,0 mm** Luft-/Kriechstrecke rund um die KNX-Insel und ein Frässchlitz unter dem Isolator.
- **X1 direkt gesteckt (seit v3.0):** Stiftleiste und Buchse liegen ganz in der KNX-Insel am linken Rand; das frühere Flachbandkabel über der Grundplatine entfällt. Die Frontplatine liegt 24 mm über der Basis, die höchsten Teile darunter (Varistor RV1, Sicherungshalter) lassen mehr als 8 mm Luft.
- Netzteil-Eingang L/N ↔ alles andere: **6 mm** als DRC-Regel (gemessen 6,05 mm), Trennung im Netzteil HLK-2M05 (Datenblatt: 3000 V AC, keine Sicherheitszulassung gefunden). Das reicht **nicht**, um 24-V-Antriebe an Ux als Schutzkleinspannung zu betrachten: Klemmen und Leitungen der Antriebe wie 230 V ausführen und behandeln.
- Nx und Abgänge ↔ übrige Basis: 1,5 mm (Funktionsisolierung bei voller Ventilspannung). Ux-Zuleitung ↔ Nx vor der Sicherung: 2 mm, im Raster der Klemme 1,6 mm.
- Netz L ↔ N am Netzteil-Eingang: mindestens 2 mm (gemessen 2,15 mm), im Raster der Klemme 1,6 mm. Als Regel in der Prüfdatei seit 22.12.2026.
- Sicherung F1: TR5 **4 A flink** (Littelfuse 370). Nicht durch eine träge ersetzen – sonst sind die Triacs bei einem Kurzschluss nicht mehr geschützt. Ausschaltvermögen 40 A, deshalb Ux über einen Leitungsschutzschalter B6 oder B10 einspeisen.
- Belastung: dauernd höchstens 0,5 A je Kanal und 3 A in Summe (siehe `hardware.md`).
- Vor der ersten Inbetriebnahme: Hochspannungstest 2,5–4 kV zwischen Ux/Nx/L/N (verbunden) und KNX.
- Erstinbetriebnahme (erster Prototyp) nur mit 24 V AC aus einem **Trenntransformator** am Ux-Eingang.
- Gehäuse für 230-V-Betrieb aus PC-FR (UL 94 V-0), kein PLA.
- Abstände lassen sich unabhängig vom KiCad-DRC nachmessen: `python3 gen/abstand.py leistung/HZA12_Base.kicad_pcb`.
