# Bestellen bei JLCPCB – HZA-12 (Grundplatine v3.1 + Universal-Frontplatine v1.1)

Zwei Platinen im selben Warenkorb:
- **Grundplatine:** Dateien in `fertigung/HZA12_Base/`
- **Frontplatine (für alle Geräte gleich):** Dateien in `common/controllerfront/kicad/front/fertigung/`

## 1. Leiterplatte
Je Platine die Gerber-ZIP-Datei hochladen (`HZA12_Base_gerber_JLCPCB.zip` bzw. `front_gerber.zip`).

| Einstellung | Grundplatine | Frontplatine |
|---|---|---|
| Lagen | 2 | **4** (Lagenaufbau JLC04161H-7628, Standard) |
| Maße | 101 × 86 mm (wird erkannt) | 101 × 36 mm (wird erkannt) |
| Dicke / Kupfer | 1,6 mm / 1 oz | 1,6 mm / 1 oz außen, 0,5 oz innen |
| Farbe | schwarz, Druck weiß | schwarz, Druck weiß |
| Oberfläche | HASL bleifrei oder ENIG | ENIG empfohlen (RP2040, feines Raster) |
| Stückzahl | 5 (Mindestmenge) | 5 |

Die Grundplatine enthält Frässchlitze – sie stehen in den Gerber-Daten, nichts extra einstellen.

## 2. Bestückung (PCB Assembly)
| Einstellung | Grundplatine | Frontplatine |
|---|---|---|
| Seite | **nur Oberseite** (Top) | **beide Seiten** (Standard-Bestückung) |
| Stückzahl bestückt | 2 oder 5 | 2 oder 5 |
| Dateien | `HZA12_Base_BOM_JLCPCB.csv`, `HZA12_Base_CPL_JLCPCB.csv` | `front_BOM_JLCPCB.csv`, `front_CPL_JLCPCB.csv` |

- **Frontplatine:** NanoBCU (M1) und die Buchse X1 (J1) stehen in der Stückliste als „selbst löten“; JLCPCB meldet sie als nicht bestückt – das ist richtig. Sind die Lichtpunkte WS2812B-2020-V6 (C52917434) nicht lieferbar, C5349955 eintragen (gleiche Anschlussfolge).
- **Die Stücklisten enthalten die JLCPCB-Teilenummern** – nach dem Hochladen ordnet JLCPCB die Teile selbst zu. Bitte die Liste einmal durchlesen: Passt die angezeigte Beschreibung zu Wert und Bauform in der Spalte „Comment“?
- **Alle Teile haben eine Nummer.** Die Sicherung F2 muss eine 2410-Sicherung (6,1 × 2,5 mm) für **250 V AC**, 0,5 A träge sein (C136377, Ersatz C1972859) – die verbreiteten 2410-Typen für 125 V sind hier falsch, und die Littelfuse-Reihe 443 ist zu lang für den Platz.
- Ist ein Teil nicht auf Lager („Fehlbetrag“), bietet JLCPCB Vorbestellung an, oder man wählt einen gleichwertigen Typ **in derselben Bauform**. Bekannte Ausweichnummer: Elko C3 C72473 statt C3347. Zuletzt knapp: TLC5925 (C527433, 13 Stück). Der Messwandler U6 sitzt seit v2.1 im SOIC-8 (C56997), weil die MSOP-Ausführung nicht lieferbar war.
- **Drehwinkel:** Drehung und Lage in den CPL-Dateien sind mit der Bauteil-Bibliothek von JLCPCB abgeglichen. Trotzdem in der Vorschau bei jedem IC, den Triacs, LEDs, dem Elko und der USB-C-Buchse der Front Pin 1 bzw. die Polung ansehen und beim Bestellen **„Confirm Parts Placement“** auswählen – dann prüft JLCPCB die Lage und fragt bei Unklarheiten nach.
- **Bauformen genau nehmen** – siehe `docs/offene-punkte.md`, Punkt 1.

## 3. Selbst kaufen und löten (je Gerät)
| Teil | Menge |
|---|---|
| WAGO 2601-1112 (12-polig) | 2 |
| WAGO 2601-1104 (4-polig, Netz und Antriebe) | 2 |
| WAGO 2601-1103 (3-polig) | 1 |
| Sicherungshalter TR5 (Littelfuse 560) + Sicherung TR5 **4 A flink** (Littelfuse 370) | 1 |
| Varistor 10D431K | 1 |
| Varistor 07D561K | 1 |
| Netzteil Hi-Link HLK-2M05 (auf die **Unterseite** der Grundplatine) | 1 |
| Stiftleiste 2 × 7 mit **langen Stiften**: PZ254V-22-14-A70-2600 (LCSC C56446369), Stiftende 23 mm über der Platine; oberen Kunststoffkörper vor dem Einlöten 1–2 mm nach unten schieben. Eine gewöhnliche Stiftleiste (6 mm) ist zu kurz: zwischen Grundplatine und Front liegen 24 mm, die Buchse der Front ist 8,5 mm hoch | 1 |
| KNX-Busklemme WAGO 243-211 mit Stiftleiste 2-polig | 1 |
| NanoBCU V2 (OpenKNX), Ausführung mit 5 V an VCC2, mit **gerader** Stiftleiste 1 × 7 auf die Rückseite der Front löten (Modul parallel zur Front, etwa 6 mm Abstand, Stifte auf der Modulseite bündig kürzen): Stift KNX ins eckige Lötauge, Modul im aufgedruckten Rahmen | 1 |
| Buchsenleiste 2 × 7, Raster 2,54 mm, 8,5 mm hoch (Rückseite der Front, X1) | 1 |

Genaue Liste je Platine: `*_Handbestueckung.csv`.

**Hinweise zum Einlöten**
- **NanoBCU nur in der 5-V-Ausführung** (VCC2 = 5 V, auf dem Modul **R4 = 33 kΩ**). Vor dem Einlöten das Modul an den KNX-Bus legen und **Pin 7 (Vcc2) gegen GND messen: 5 V**. Zeigt er etwa 3,3 V, ist es die falsche Ausführung – nicht einlöten.
- **KNX-Stecker:** Das Stiftmaß des Busklemmen-Steckers ist noch **nicht am Datenblatt gegen die Bohrung geprüft** (Lötbild: Bohrung 1,1 mm). Vor der Bestellung mit einem echten Stecker vergleichen.
- **Reihenfolge Netzteil:** Das Netzteil PS1 (Unterseite) verdeckt die Lötstellen von **RV2 und J4**. Deshalb **RV2 und J4 zuerst** einlöten, ihre Stifte auf der Unterseite kurz abschneiden, erst danach PS1.

## 4. Danach
Gehäuse drucken (`gehaeuse/druck/`), Test-Firmware aufspielen (`firmware/testfirmware/`), Inbetriebnahme nach `docs/offene-punkte.md`. Vorher `docs/sicherheit.md` lesen.
