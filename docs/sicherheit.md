# Sicherheit

- 230-V-Gerät: Aufbau, Prüfung und Einbau nur durch eine Elektrofachkraft. Prototyp ohne Zulassung.
- **Die ganze Grundplatine liegt auf Ux-Potential** – auch die Logik (TLC5925, Messwandler, Wächter, 5-V-Schiene). Nichts auf der Grundplatine im Betrieb berühren oder mit einem geerdeten Messgerät (Oszilloskop, USB-Logikanalysator) antasten. Zum Messen Ux aus einem Trenntransformator oder mit 24 V AC speisen.
- Berührbar und Schutzkleinspannung sind nur: KNX-Klemme, 1-Wire-Klemme, Stecker X1 mit Flachbandkabel, die ganze Frontplatine mit USB.
- Trennung Ux/Basis ↔ KNX/Front: verstärkte Isolierung durch den ISO7762 (breites SOIC-16), auf der Platine **8,0 mm** Luft-/Kriechstrecke rund um die KNX-Insel und ein Frässchlitz unter dem Isolator.
- **Flachbandkabel X1:** Es führt Schutzkleinspannung, läuft aber über die Grundplatine. Seine dünne Isolierung allein gilt nicht als verstärkt. Kabel kurz halten (ca. 45 mm), direkt nach oben führen und mit Isolierschlauch überziehen, sodass es keine Bauteile der Grundplatine berühren kann.
- Netzteil-Eingang L/N ↔ alles andere: **6 mm** als DRC-Regel (gemessen 7,25 mm), Trennung im Netzteil HLK-2M05. Damit bleiben 24-V-Antriebe an Ux Schutzkleinspannung, auch wenn das Netzteil an 230 V hängt.
- Nx und Abgänge ↔ übrige Basis: 1,5 mm (Funktionsisolierung bei voller Ventilspannung). Ux-Zuleitung ↔ Nx vor der Sicherung: 2 mm, im Raster der Klemme 1,6 mm.
- Sicherung F1: TR5 **4 A flink** (Littelfuse 370). Nicht durch eine träge ersetzen – sonst sind die Triacs bei einem Kurzschluss nicht mehr geschützt. Ausschaltvermögen 40 A, deshalb Ux über einen Leitungsschutzschalter B6 oder B10 einspeisen.
- Belastung: dauernd höchstens 0,5 A je Kanal und 3 A in Summe (siehe `hardware.md`).
- Vor der ersten Inbetriebnahme: Hochspannungstest 2,5–4 kV zwischen Ux/Nx/L/N (verbunden) und KNX.
- Erstinbetriebnahme nur mit 24 V AC am Ux-Eingang.
- Gehäuse für 230-V-Betrieb aus PC-FR (UL 94 V-0), kein PLA.
- Abstände lassen sich unabhängig vom KiCad-DRC nachmessen: `python3 gen/abstand.py leistung/HZA12_Base.kicad_pcb`.
