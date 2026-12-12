# Fertigung bei JLCPCB

- 2 Lagen, 1,6 mm, 1 oz, HASL bleifrei oder ENIG; Basisplatine **mit Fräsungen** (Schlitze in Edge.Cuts sind enthalten).
- SMT-Bestückung oben: BOM + CPL hochladen. Die Drehwinkel im CPL kommen direkt aus KiCad – in der JLC-Vorschau jedes IC/Polungsteil kontrollieren (Pin-1-Markierung).
- Handbestückung: WAGO-Klemmen, Sicherungshalter TR5, Varistoren, HLK-2M05, Stiftleisten, KNX-Klemme, XIAO RP2040, NanoBCU.
- Bei Teilen ohne LCSC-Nummer in der BOM (z. B. TLP3910, ABS10, BC847BPN, BSS126, Z-Diode, PCA9555, 74AHCT1G125, Taster, 0,47 Ω, SMD-Sicherung) bitte im JLC-Katalog ein passendes Teil wählen. Die eingetragenen Nummern für Widerstände/Kondensatoren sind gängige Basic-Teile – kurz gegenprüfen.

- **Optik der Familie:** Lötstopplack **schwarz**, Bestückungsdruck **weiß** auswählen.
- Dateien je Platine in `hardware/fertigung/<Platine>/`:
  - `*_gerber_JLCPCB.zip` – direkt hochladen
  - `*_BOM_JLCPCB.csv`, `*_CPL_JLCPCB.csv` – für die SMT-Bestückung
  - `*_Handbestueckung.csv` – Teile, die selbst gelötet werden
- Module: NanoBCU V2 (OpenKNX/Ing-Dom), Seeed XIAO RP2040.
