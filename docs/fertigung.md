# Fertigung bei JLCPCB

- 2 Lagen, 1,6 mm, 1 oz, HASL bleifrei oder ENIG; Basisplatine **mit Fräsungen** (Schlitze in Edge.Cuts sind enthalten).
- SMT-Bestückung: BOM + CPL hochladen. Die Basis ist **einseitig** bestückt (alle SMD-Teile oben; unten nur das Netzteil zum Selbstlöten). Die Front wird **beidseitig** bestückt: ein Teil der Stützkondensatoren liegt auf der Rückseite. Drehung und Lage im CPL kommen aus der Bauteil-Bibliothek von JLCPCB (`common/werkzeuge/cpl_pruefen.py`) – trotzdem in der JLC-Vorschau jedes IC/Polungsteil kontrollieren (Pin-1-Markierung).
- Handbestückung: WAGO-Klemmen, Sicherungshalter TR5 mit Sicherung 4 A **flink**, Varistoren, HLK-2M05, Stiftleiste 2 × 7 mit langen Stiften (Stiftende 19–23 mm über der Platine, wegen 24 mm Stapelabstand), KNX-Klemme, NanoBCU.
- **Reihenfolge:** Varistor RV2 zuerst einlöten und seine Drähte auf der Unterseite **bündig abschneiden**; das Netzteil HLK-2M05 sitzt genau darüber und lässt sich danach dort nicht mehr löten. Netzteil erst danach einsetzen und auf geraden Sitz prüfen.
- Alle Teile der BOM haben eine LCSC-Nummer (Stand 22.12.2026, siehe [lieferbarkeit.md](lieferbarkeit.md)).

- **Bauformen genau nehmen:** BT137S-600E (DPAK), CA-IS3762LW, SN74LVC1G123DCTR (SM8), MCP3202-CI/SN (SOIC-8), MCP6002-I/SN, Messwiderstand 50 mΩ 1 % 2512 (mindestens 1 W), Ferritperle 1206 ≥ 1,5 A (z. B. BLM31PG121SN1L, ersatzweise 0-Ω-Brücke).
- **Optik der Familie:** Lötstopplack **schwarz**, Bestückungsdruck **weiß** auswählen.
- Dateien je Platine in `fertigung/<Platine>/`:
  - `*_gerber_JLCPCB.zip` – direkt hochladen
  - `*_BOM_JLCPCB.csv`, `*_CPL_JLCPCB.csv` – für die SMT-Bestückung
  - `*_Handbestueckung.csv` – Teile, die selbst gelötet werden
- Modul: NanoBCU V2 (OpenKNX/Ing-Dom). Der RP2040 sitzt direkt auf der Front.
