# Sicherheit (Grundplatine v4.0, 8 TE)

> **Warnung:** Alle Klemmen der Antriebe führen Netzspannung: oben jede Ventil- und N-Klemme, unten L L N N. Auf der Grundplatine liegt Netzspannung im oberen Streifen (Klemmen, Triacs, Optokoppler-Ausgang) und rechts unten (Sicherung, Stromwandler, Varistor, Klemme L L N N). Den **ersten Prototyp nur mit 24 V AC aus einem Sicherheitstransformator** betreiben.

- 230-V-Gerät: Aufbau, Prüfung und Einbau nur durch eine Elektrofachkraft. Prototyp ohne Zulassung.
- **Schutzkleinspannung** sind: KNX-Klemme, 1-Wire-Klemme, X1, die ganze Frontplatine mit USB und auf der Grundplatine die Logik (TLC5925, Wächter, Messverstärker, MCP3202, LED-Seite der Optokoppler, Sekundärseite des Stromwandlers). Seit v4.0 wird die Basis aus dem Bus versorgt; es gibt kein Netzteil und keinen Isolator mehr.
- **Isolationskoordination:** 230 V, Überspannungskategorie III, Verschmutzungsgrad 2. Verstärkte Isolierung → Bemessungsstoßspannung 6 kV → Luftstrecke 5,5 mm, Kriechstrecke 2 × 3,2 mm. Auf der Platine gilt überall **6,4 mm** zwischen Netz und Schutzkleinspannung (DRC-Regel, auch für Kupferflächen), gemessen 6,45 mm.
- **Trennstellen:**
  - 12 Optotriacs MOC3063 (Isolationsprüfspannung 5 kV): Lötflächen 6,16 mm auseinander (≥ 5,5 mm Luftstrecke), gefräster Schlitz 9 × 1 mm dazwischen, Kriechweg über 7 mm.
  - Stromwandler ZMCT103C (4,5 kV): Primär ist ein isolierter Draht durch das Loch. Lötaugen des Drahts 10 mm von den Sekundärstiften.
  - Lagenwechsel: Die L-Zuleitung der Triacs läuft am rechten Rand auf der Unterseite unter Leitungen der Schutzkleinspannung auf der Oberseite hindurch; dazwischen liegen 1,6 mm FR4 (feste Isolierung, mehr als die 0,4 mm, die für verstärkte Isolierung durch eine Leiterplatte verlangt werden). Auf derselben Lage bleiben überall 6,4 mm.
- **Netz untereinander:** L ↔ N mindestens 2 mm, Ventile untereinander, gegen N und gegen L mindestens 1,5 mm (Funktionsisolierung); im Raster der Klemmen 2,6 mm zwischen den Lötaugen.
- **Klemmen:** WAGO 2604 (4 kV/320 V) für alle Netzanschlüsse. Die kleinen WAGO 2601 (2,5 kV) nur noch für 1-Wire.
- **Sicherung F1:** Feinsicherung 5 × 20 mm, **2 A flink**, keramisch, Ausschaltvermögen 1500 A (z. B. Littelfuse 0216002.MXP oder gleichwertig F2A H 250 V). Nicht durch eine träge oder stärkere ersetzen – sonst sind die Triacs bei einem Kurzschluss nicht mehr geschützt. Vorsicherung Leitungsschutzschalter B6 oder B10.
- **Gehäuse öffnen** (Sicherung tauschen, Primärdraht prüfen) nur spannungsfrei: Antriebsspannung **und** KNX abschalten.
- Vor der ersten Inbetriebnahme: Hochspannungsprüfung 4 kV (eine Minute, Strombegrenzung) zwischen allen Netzklemmen (L, N, alle Ventile verbunden) und KNX/1-Wire.
- Gehäuse für 230-V-Betrieb aus PC-FR (UL 94 V-0), kein PLA.
- Abstände unabhängig vom KiCad-DRC nachmessen: `python3 gen/abstand.py leistung/HZA12_Base.kicad_pcb`.
