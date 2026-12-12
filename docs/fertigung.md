# Fertigung bei JLCPCB

- 2 Lagen, 1,6 mm, 1 oz, HASL bleifrei oder ENIG; Basisplatine **mit Fräsungen** (Schlitze in Edge.Cuts sind enthalten).
- SMT-Bestückung: BOM + CPL hochladen. Die Basis ist **beidseitig** bestückt (Unterseite: MCP3202, 74LVC1G123, R7, C7, C9, U4, R6) – im CPL steht die Lage (`Top`/`Bottom`). Auf der Front liegen die Stützkondensatoren C42–C44, C48, C49 neben dem RP2040 ebenfalls unten. Die Drehwinkel im CPL kommen direkt aus KiCad – in der JLC-Vorschau jedes IC/Polungsteil kontrollieren (Pin-1-Markierung).
- Handbestückung: WAGO-Klemmen, Sicherungshalter TR5, Varistoren, HLK-2M05, Stiftleisten 2 × 7, KNX-Klemme, NanoBCU; dazu ein 14-poliges Flachbandkabel mit IDC-Buchsen (ca. 45 mm).
- Bei Teilen ohne LCSC-Nummer in der BOM (z. B. TLP3910, ABS10, BC847BPN, Z-Diode, ISO7762, MCP3202, 74LVC1G123, Taster, 0,22 Ω, Ferritperle L1, SMD-Sicherung) bitte im JLC-Katalog ein passendes Teil wählen. Die eingetragenen Nummern für Widerstände/Kondensatoren sind gängige Basic-Teile – kurz gegenprüfen.

- **Bauformen genau nehmen:** ISO7762DWR (ohne „F“), SN74LVC1G123DCTR (SM8), MCP3202-CI/MS, TLP3910 (SO6L), Shunt 0,22 Ω 1206 (0,25 W genügt), Ferritperle 1206 ≥ 1,5 A (z. B. BLM31PG121SN1L, ersatzweise 0-Ω-Brücke).
- **Optik der Familie:** Lötstopplack **schwarz**, Bestückungsdruck **weiß** auswählen.
- Dateien je Platine in `fertigung/<Platine>/`:
  - `*_gerber_JLCPCB.zip` – direkt hochladen
  - `*_BOM_JLCPCB.csv`, `*_CPL_JLCPCB.csv` – für die SMT-Bestückung
  - `*_Handbestueckung.csv` – Teile, die selbst gelötet werden
- Modul: NanoBCU V2 (OpenKNX/Ing-Dom). Der RP2040 sitzt direkt auf der Front.
