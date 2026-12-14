# Fertigung bei JLCPCB

- 2 Lagen, 1,6 mm, 1 oz, HASL bleifrei oder ENIG; Basisplatine **mit Fräsungen** (Schlitze in Edge.Cuts sind enthalten).
- SMT-Bestückung: BOM + CPL hochladen. Die Basis ist **einseitig** bestückt (alle SMD-Teile oben; unten nur das Netzteil zum Selbstlöten). Die Front wird **beidseitig** bestückt: fünf Stützkondensatoren (C42–C44, C48, C49) liegen unter dem RP2040. Die Drehwinkel im CPL kommen direkt aus KiCad – in der JLC-Vorschau jedes IC/Polungsteil kontrollieren (Pin-1-Markierung).
- Handbestückung: WAGO-Klemmen, Sicherungshalter TR5 mit Sicherung 4 A **flink**, Varistoren, HLK-2M05, Stiftleiste 2 × 7 mit langen Stiften (Stiftende 17–20 mm über der Platine, wegen 22 mm Stapelabstand), KNX-Klemme, NanoBCU; (früher Flachbandkabel – entfällt seit v3.0) (ca. 45 mm).
- Bei Teilen ohne LCSC-Nummer in der BOM (z. B. ISO7762, MCP3202, MCP6002, 74LVC1G123, Messwiderstand 50 mΩ, 200 kΩ, 10 nF, Ferritperle L1, Elko, SMD-Sicherung, Taster) bitte im JLC-Katalog ein passendes Teil wählen. Die eingetragenen Nummern für Widerstände/Kondensatoren sind gängige Basic-Teile – kurz gegenprüfen.

- **Bauformen genau nehmen:** BT137S-600D (DPAK), ISO7762FDWR (mit „F“), SN74LVC1G123DCTR (SM8), MCP3202-CI/SN (SOIC-8), MCP6002-I/SN, Messwiderstand 50 mΩ 1 % 2512 (mindestens 1 W), Ferritperle 1206 ≥ 1,5 A (z. B. BLM31PG121SN1L, ersatzweise 0-Ω-Brücke).
- **Optik der Familie:** Lötstopplack **schwarz**, Bestückungsdruck **weiß** auswählen.
- Dateien je Platine in `fertigung/<Platine>/`:
  - `*_gerber_JLCPCB.zip` – direkt hochladen
  - `*_BOM_JLCPCB.csv`, `*_CPL_JLCPCB.csv` – für die SMT-Bestückung
  - `*_Handbestueckung.csv` – Teile, die selbst gelötet werden
- Modul: NanoBCU V2 (OpenKNX/Ing-Dom). Der RP2040 sitzt direkt auf der Front.
