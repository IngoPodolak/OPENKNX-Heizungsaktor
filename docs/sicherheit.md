# Sicherheit

- 230-V-Gerät: Aufbau, Prüfung und Einbau nur durch eine Elektrofachkraft. Prototyp ohne Zulassung.
- Trennung Netz/Lastspannung ↔ KNX/SELV: verstärkte Isolierung, **8 mm** Luft-/Kriechstrecke mit Frässchlitz (Designrichtlinie, Abschnitt 5). Trennbauteile: TLP3910 (Kanäle), ACS724 (Strommessung), HLK-2M05 (Netzteil), ISO7762 (SPI zur Front). Zusätzlich 2 mm zwischen Basis-Kleinspannung und KNX-Seite (funktionale Trennung über den ISO7762).
- Lastspannung Ux ↔ Netzteil-Einspeisung L/N: **6 mm** als DRC-Regel (gemessen 7,25 mm). Damit bleiben 24-V-Antriebe an Ux Schutzkleinspannung; unterschiedliche Außenleiter sind möglich.
- Ux-Zuleitung ↔ Nx vor der Sicherung F1: 2,5 mm, an einer 10 mm langen Engstelle neben dem Stromsensor 1,5 mm (dort hat der 8-mm-Abstand zur Kleinspannung Vorrang). Hinter der Sicherung zwischen Nachbarkanälen mindestens 0,85 mm (Sperrstreifen).
- Vorsicherung: Die Sicherung F1 (TR5, 4 A träge) hat nur ein kleines Ausschaltvermögen. Ux deshalb über einen Leitungsschutzschalter B6 oder B10 einspeisen.
- Belastung: dauernd höchstens 0,35 A je Kanal und 2 A in Summe (siehe `hardware.md`).
- Abstände lassen sich unabhängig vom KiCad-DRC nachmessen: `python3 gen/abstand.py leistung/HZA12_Base.kicad_pcb`.
- Vor der ersten Inbetriebnahme: Hochspannungstest 2,5–4 kV zwischen Netzseite und KNX.
- Erstinbetriebnahme nur mit 24 V am Ux-Eingang und Strombegrenzung.
- Gehäuse für 230-V-Betrieb aus PC-FR (UL 94 V-0), kein PLA.
