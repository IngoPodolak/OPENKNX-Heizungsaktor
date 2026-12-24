# Fertigung bei JLCPCB

- 2 Lagen, **1,6 mm** (Teil der Isolierung), 1 oz, HASL bleifrei oder ENIG; Basisplatine **mit Fräsungen** (Schlitze in Edge.Cuts sind enthalten).
- SMT-Bestückung: BOM + CPL hochladen. Die Basis ist **einseitig** bestückt (alle SMD-Teile oben). Die Front wird **beidseitig** bestückt: ein Teil der Stützkondensatoren liegt auf der Rückseite. Drehung und Lage im CPL kommen aus der Bauteil-Bibliothek von JLCPCB (`common/werkzeuge/cpl_pruefen.py`) – trotzdem in der JLC-Vorschau jedes IC/Polungsteil kontrollieren (Pin-1-Markierung).
- Handbestückung (Grundplatine v4.0): WAGO 2604 und 2601, zwei Sicherungsclips 5 × 20 mit Feinsicherung 2 A **flink**, Stromwandler ZMCT103C mit Primärdraht von Hand, Varistor 10D431K, Stiftleiste 2 × 7 mit langen Stiften (Stiftende 19–23 mm über der Platine, wegen 24 mm Stapelabstand), KNX-Klemme, NanoBCU. Einzelheiten in `fertigung/Bestellanleitung.md`.
- Alle Teile der BOM haben eine LCSC-Nummer (Stand 22.12.2026, siehe [lieferbarkeit.md](lieferbarkeit.md)).

- **Bauformen genau nehmen:** BT137S-600D (DPAK), MOC3063S-TA1 (SMD-6, Fuß-Form S), SN74LVC1G123DCTR (SM8), MCP3202-CI/SN (SOIC-8), MCP6002-I/SN, Bürde 200 Ω 1 % 0805.
- **Optik der Familie:** Lötstopplack **schwarz**, Bestückungsdruck **weiß** auswählen.
- Dateien je Platine in `fertigung/<Platine>/`:
  - `*_gerber_JLCPCB.zip` – direkt hochladen
  - `*_BOM_JLCPCB.csv`, `*_CPL_JLCPCB.csv` – für die SMT-Bestückung
  - `*_Handbestueckung.csv` – Teile, die selbst gelötet werden
- Modul: NanoBCU V2 (OpenKNX/Ing-Dom). Der RP2040 sitzt direkt auf der Front.
