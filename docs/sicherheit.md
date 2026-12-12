# Sicherheit

- 230-V-Gerät: Aufbau, Prüfung und Einbau nur durch eine Elektrofachkraft. Prototyp ohne Zulassung.
- Trennung Netz/Lastspannung ↔ KNX/SELV: verstärkte Isolierung, **8 mm** Luft-/Kriechstrecke mit Frässchlitz (Designrichtlinie, Abschnitt 5). Trennbauteile: TLP3910 (Kanäle), ACS724 (Strommessung), HLK-2M05 (Netzteil), ISO7762 (SPI zur Front). Zusätzlich 2 mm zwischen Basis-Kleinspannung und KNX-Seite (funktionale Trennung über den ISO7762).
- Lastspannung Ux ↔ Netzteil-Einspeisung L/N: **4 mm** (unterschiedliche Außenleiter möglich).
- Vor der ersten Inbetriebnahme: Hochspannungstest 2,5–4 kV zwischen Netzseite und KNX.
- Erstinbetriebnahme nur mit 24 V am Ux-Eingang und Strombegrenzung.
- Gehäuse für 230-V-Betrieb aus PC-FR (UL 94 V-0), kein PLA.
