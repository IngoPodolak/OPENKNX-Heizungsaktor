# Bestellen bei JLCPCB – HZA-12 (Grundplatine v4.0, 8 TE + Universal-Frontplatine)

> Noch nicht bestellt. Vorher [offene Punkte](../docs/offene-punkte.md) lesen. Der frühere Entwurf (v3.1, 6 TE) liegt in [`archiv/v3.1-6TE/`](../archiv/v3.1-6TE/README.md).

Zwei Platinen im selben Warenkorb:
- **Grundplatine:** Dateien in `fertigung/HZA12_Base/`
- **Frontplatine (für alle Geräte gleich, unverändert):** Dateien in `common/controllerfront/kicad/front/fertigung/`

## 1. Leiterplatte
| Einstellung | Grundplatine | Frontplatine |
|---|---|---|
| Datei | `HZA12_Base_gerber_JLCPCB.zip` | `front_gerber.zip` |
| Lagen | 2 | **4** (Lagenaufbau JLC04161H-7628) |
| Maße | 136 × 86 mm (wird erkannt) | 101 × 36 mm |
| Dicke / Kupfer | 1,6 mm / 1 oz | 1,6 mm / 1 oz außen, 0,5 oz innen |
| Farbe | schwarz, Druck weiß | schwarz, Druck weiß |
| Oberfläche | HASL bleifrei oder ENIG | ENIG empfohlen |
| Stückzahl | 5 | 5 |

Die Grundplatine hat 12 Frässchlitze (unter den Optokopplern). Sie stehen in den Gerber-Daten, nichts extra einstellen. **Die Dicke von 1,6 mm ist Teil der Isolierung** (Lagenwechsel am rechten Rand) – nicht dünner bestellen.

## 2. Bestückung (PCB Assembly)
| Einstellung | Grundplatine | Frontplatine |
|---|---|---|
| Seite | **nur Oberseite** | beide Seiten |
| Stückzahl bestückt | 2 oder 5 | 2 oder 5 |
| Dateien | `HZA12_Base_BOM_JLCPCB.csv`, `HZA12_Base_CPL_JLCPCB.csv` | `front_BOM_JLCPCB.csv`, `front_CPL_JLCPCB.csv` |

- Alle SMD-Teile haben eine JLCPCB-Nummer. Knapp waren zuletzt: TLC5925 (C527433, 13 Stück), Wächter SN74LVC1G123DCT (C123302, 292 Stück).
- **Drehwinkel:** Die Optokoppler, ICs und Widerstände sind mit der Bauteil-Bibliothek von JLCPCB abgeglichen. Für die Triacs BT137S-600D-GK (C18186226) hat die Bibliothek keine Lötflächen; Drehung (270°) und Mitte sind am gleichen Gehäuse C256458 nachgerechnet. In der Vorschau prüfen: **Kühlfahne oben, zu den Klemmen hin**, Beine unten. Beim Bestellen **„Confirm Parts Placement“** wählen.
- Die bedrahteten Teile (Klemmen, Sicherungsclips, Stromwandler, Varistor) kann JLCPCB mit THT-Bestückung setzen oder man lötet sie selbst (Liste `HZA12_Base_Handbestueckung.csv`, alle mit LCSC-Nummer).

## 3. Selbst kaufen und löten (je Gerät)
| Teil | Menge |
|---|---|
| WAGO 2604-1108 (8-polig, Raster 5 mm), C3817820 | 3 |
| WAGO 2604-1104 (4-polig, Raster 5 mm, L L N N), C3309598 | 1 |
| WAGO 2601-1103 (3-polig, 1-Wire), C7472698 | 1 |
| Sicherungsclip Littelfuse 01000056Z, C151074 | 2 |
| Feinsicherung 5 × 20 mm **2 A flink** (keramisch, z. B. Littelfuse 0216002.MXP) – in jedem Elektronik- und Baumarkt | 1 |
| Stromwandler ZMCT103C, C94571 | 1 |
| Varistor 10D431K, C233183 | 1 |
| **Primärdraht** für den Stromwandler: H07V-K 1,5 mm², ca. 4 cm, Enden abisoliert und verzinnt: durch das Loch des Wandlers, Enden in die Lötaugen vor und hinter dem Wandler | 1 |
| Stiftleiste 2 × 7 mit **langen Stiften** (z. B. PZ254V-22-14-A70-2600, C56446369), Stiftende 23 mm über der Platine | 1 |
| KNX-Busklemme WAGO 243-211 mit Stiftleiste 2-polig | 1 |
| NanoBCU V2 (OpenKNX, 5 V an VCC2) und Buchsenleiste 2 × 7, 8,5 mm hoch, für die Front | je 1 |

## 4. Hinweise zum Einlöten
- **Stromwandler:** zuerst den Wandler einlöten, dann den Primärdraht durchführen. Der Draht darf keine Sekundärstifte berühren; Isolierung bis an die Lötaugen.
- **Sicherungsclips:** Haben die Clips einen Anschlag, zeigt er nach außen (zu den Kappen der Sicherung hin).
- **NanoBCU:** 5 V an VCC2 (R4 = 33 kΩ, an Pin 7 nachmessen), wie bei allen Geräten der Familie.
- **Hochspannungsprüfung** nach dem Löten, siehe `docs/sicherheit.md`.

## 5. Danach
Gehäuse drucken (`gehaeuse/druck/`, 8 TE), Test-Firmware aufspielen (`firmware/testfirmware/`), Inbetriebnahme nach `docs/offene-punkte.md`.
