# Bestellen bei JLCPCB – HZA-12 (Grundplatine v3.0 + Universal-Frontplatine)

Zwei Bestellungen im selben Warenkorb: Grundplatine (hier) und die Universal-Frontplatine aus `common/controllerfront/kicad/front/fertigung/` (4 Lagen, Anleitung in `common/controllerfront/kicad/README.md`). Die Spalte „Frontplatine“ unten gilt nicht mehr – die Front hat 4 Lagen und 101 × 36 mm.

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

- **Die Stücklisten enthalten die JLCPCB-Teilenummern** – nach dem Hochladen ordnet JLCPCB die Teile selbst zu. Bitte die Liste einmal durchlesen: Passt die angezeigte Beschreibung zu Wert und Bauform in der Spalte „Comment“?
- **Alle Teile haben eine Nummer.** Die Sicherung F2 muss eine 2410-Sicherung (6,1 × 2,5 mm) für **250 V AC**, 0,5 A träge sein (C136377, Ersatz C1972859) – die verbreiteten 2410-Typen für 125 V sind hier falsch, und die Littelfuse-Reihe 443 ist zu lang für den Platz.
- Ist ein Teil nicht auf Lager („Fehlbetrag“), bietet JLCPCB Vorbestellung an, oder man wählt einen gleichwertigen Typ **in derselben Bauform**. Bekannte Ausweichnummer: Elko C3 C72473 statt C3347. Zuletzt knapp: ISO7762FDWR (C5216457) – Ersatz Chipanalog CA-IS3762LW (gleiche Pinbelegung, Ruhepegel low). Der Messwandler U6 sitzt seit v2.1 im SOIC-8 (C56997), weil die MSOP-Ausführung nicht lieferbar war.
- **Drehwinkel:** Die CPL-Dateien sind mit der üblichen Korrekturtabelle (JLCKicadTools) auf die JLCPCB-Zählweise umgerechnet. Trotzdem in der Vorschau bei jedem IC, den Triacs, LEDs und dem Elko Pin 1 bzw. die Polung ansehen und beim Bestellen **„Confirm Parts Placement“** auswählen – dann prüft JLCPCB die Lage und fragt bei Unklarheiten nach.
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
| Stiftleiste 2 × 7 mit **langen Stiften**: Stiftende 17–20 mm über der Platine (z. B. Gesamtlänge 21 mm bei 3 mm Lötseite), Raster 2,54 mm (Grundplatine). Eine gewöhnliche Stiftleiste (6 mm) ist zu kurz: zwischen Grundplatine und Front liegen 22 mm, die Buchse der Front ist 8,5 mm hoch | 1 |
| KNX-Busklemme WAGO 243-211 mit Stiftleiste 2-polig | 1 |
| NanoBCU V2 (OpenKNX), Ausführung mit 5 V an VCC2, Buchsenleiste 1 × 7 | 1 |

Genaue Liste je Platine: `*_Handbestueckung.csv`.

## 4. Danach
Gehäuse drucken (`gehaeuse/stl/`), Test-Firmware aufspielen (`firmware/testfirmware/`), Inbetriebnahme nach `docs/offene-punkte.md`. Vorher `docs/sicherheit.md` lesen.
