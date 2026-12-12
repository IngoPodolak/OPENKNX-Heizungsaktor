# Bestellen bei JLCPCB – HZA-12 (Grundplatine v2.0, Frontplatine v1.1)

Zwei Bestellungen im selben Warenkorb: Grundplatine und Frontplatine.

## 1. Leiterplatte
Je Platine die Datei `*_gerber_JLCPCB.zip` hochladen.

| Einstellung | Grundplatine `HZA12_Base` | Frontplatine `HZA12_Front` |
|---|---|---|
| Lagen | 2 | 2 |
| Maße | 101 × 86 mm (wird erkannt) | 101 × 43 mm |
| Dicke / Kupfer | 1,6 mm / 1 oz | 1,6 mm / 1 oz |
| Farbe | schwarz, Druck weiß | schwarz, Druck weiß |
| Oberfläche | HASL bleifrei oder ENIG | ENIG empfohlen (RP2040, feines Raster) |
| Stückzahl | 5 (Mindestmenge) | 5 |

Die Grundplatine enthält Frässchlitze – sie stehen in den Gerber-Daten, nichts extra einstellen.

## 2. Bestückung (PCB Assembly)
| Einstellung | Grundplatine | Frontplatine |
|---|---|---|
| Seite | **nur Oberseite** (Top) | **beide Seiten** (Standard-Bestückung) |
| Stückzahl bestückt | 2 oder 5 | 2 oder 5 |
| Dateien | `*_BOM_JLCPCB.csv` und `*_CPL_JLCPCB.csv` | ebenso |

- In der Vorschau bei jedem IC, den Triacs, LEDs und dem Elko die Lage von Pin 1 bzw. Polung prüfen. Die Drehwinkel kommen aus KiCad und stimmen bei JLCPCB nicht immer.
- Teile **ohne** LCSC-Nummer in der BOM im Katalog auswählen. Grundplatine: Messwiderstand 50 mΩ 1 % 2512 (≥ 1 W), MCP6002-I/SN, MCP3202-CI/MS, SN74LVC1G123DCTR, ISO7762DWR (ohne „F“), PESD5V0S2BT, 200 kΩ 0603, 10 nF 0603, 22 µF 1206, Elko 100 µF/10 V 5 × 5,4 mm, Ferritperle 1206 (ersatzweise 0 Ω), SMD-Sicherung 2410 0,5 A träge 250 V, 47 Ω 0402. Frontplatine: Taster, 74AHCT1G125, 33 Ω 0402.
- Was nicht lagert, lässt sich vorbestellen („Pre-order“/„Global Sourcing“) oder weglassen und selbst löten.
- **Bauformen genau nehmen** – siehe `docs/offene-punkte.md`, Punkt 1.

## 3. Selbst kaufen und löten (je Gerät)
| Teil | Menge |
|---|---|
| WAGO 2601-1112 (12-polig) | 2 |
| WAGO 2601-1104 (4-polig) | 2 |
| WAGO 2601-1103 (3-polig) | 1 |
| Sicherungshalter TR5 (Littelfuse 560) + Sicherung TR5 **4 A flink** (Littelfuse 370) | 1 |
| Varistor 10D431K | 1 |
| Varistor 07D561K | 1 |
| Netzteil Hi-Link HLK-2M05 (auf die **Unterseite** der Grundplatine) | 1 |
| Stiftleiste 2 × 7, Raster 2,54 mm (Grundplatine und Front) | 2 |
| Flachbandkabel 14-polig mit zwei IDC-Buchsen, ca. 45 mm, dazu Isolierschlauch | 1 |
| KNX-Busklemme WAGO 243-211 mit Stiftleiste 2-polig | 1 |
| NanoBCU V2 (OpenKNX), Ausführung mit 5 V an VCC2, Buchsenleiste 1 × 7 | 1 |

Genaue Liste je Platine: `*_Handbestueckung.csv`.

## 4. Danach
Gehäuse drucken (`gehaeuse/stl/`), Test-Firmware aufspielen (`firmware/testfirmware/`), Inbetriebnahme nach `docs/offene-punkte.md`. Vorher `docs/sicherheit.md` lesen.
