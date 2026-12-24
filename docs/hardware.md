# Hardware HZA-12 (v2.0)

Aufbau nach der [Designrichtlinie der OpenKNX-Familie, 4. Fassung](../common/designrichtlinie.md): **ein** Controller (RP2040) auf der gemeinsamen [Controllerfront](../common/controllerfront/README.md), die Basis hat keinen eigenen Mikrocontroller.

## Eckdaten

| | |
|---|---|
| Kanäle | 12 Ausgänge für thermoelektrische Stellantriebe (stromlos zu oder stromlos offen) |
| Lastspannung Ux | 24 V AC **oder** 230 V AC (nur Wechselspannung), gemeinsam für alle Kanäle (Klemme „ANTRIEBE“ unten: L L N N, durchbrückbar; intern Ux/Nx) |
| Strom je Kanal | bis 0,5 A Dauerstrom (typ. Stellantrieb 1–3 W, Einschaltstrom bis ca. 300 mA) |
| Strom gesamt | Sicherung TR5 4 A **flink** (auf die Triacs abgestimmt) |
| Schaltelement | Triac je Kanal, geräuschlos, verschleißfrei, für PWM geeignet |
| Kurzschlussschutz | flinke Sicherung 4 A (auf die Triacs abgestimmt) und Abschaltung durch die Firmware über die Strommessung |
| Diagnose | Summenstrommessung (Messwiderstand, zwei Bereiche) → Überlast, Kurzschluss, „Antrieb fehlt“, „Ux fehlt“ |
| Ausfallzustand | Wächter auf der Basis: bleiben die Übernahme-Impulse der Front aus (Absturz, Busausfall, Front gezogen), werden alle Ausgänge stromlos |
| Fühler | 1-Wire-Eingang (GND/DQ/3,3 V) z. B. für DS18B20 als Vor- und Rücklauffühler, DS2484-Master auf der Front |
| Versorgung | Front und Trennstufe aus dem KNX-Bus (NanoBCU), Leistungsteil aus 230 V über HLK-2M05 (Klemmen L L N N, durchbrückbar) |
| Bedienung | je Kanal 1 Taster + 1 RGB-Lichtpunkt, dazu NETZ, HAND (Taster + Lichtpunkt), PROG-Taster + LED |
| Firmware-Update | USB-C vorne im Servicefeld (unter der Magnetkappe), BOOT- und RESET-Taster |
| Gehäuse | 6 TE (106 × 90 × 60,5 mm), Hutschiene oder Aufputz, 3D-Druck schwarz/weiß |

## Ansicht von vorne (eingebaut)
```
 oben   [A1 N][A2 N] … [A12 N]          ← Abgänge zu den Reihenklemmen / Stellantrieben
        ┌──────────────────────────────────────────────┐
 Front  │ PROG  ● 1  ● 2  …  ● 12          ● NETZ        │
        │  ●    ▢    ▢       ▢             ● HAND        │
        │ USB-C                             ▢ HAND       │
        │ BOOT RST                                       │
        └──────────────────────────────────────────────┘
 unten  [1-Wire] [KNX]            [L L N N Netz]  [L L N N Antriebe]  ← Fühler, Bus, Einspeisung von LS/FI
```

## Basisplatine (101 × 86 mm, `leistung/`)
- **Klemmen oben** (WAGO 2601, 2 × 12-polig): je Kanal A (geschaltet) und N.
- **Klemmen unten** (von links): 1-Wire (GND/DQ/3,3 V), KNX-Busklemme (Pole nebeneinander, + rechts, Leitung von unten), „NETZ“ L L N N (Versorgung Netzteil, durchbrückbar), „ANTRIEBE“ L L N N (Ventilspannung 24/230 V~, intern Nx/Ux, durchbrückbar). Seit v3.0 sitzt die KNX-Insel links, weil X1 der Universal-Front am linken Rand liegt.
- **Je Kanal:** ein Triac BT137S-600E (DPAK, 8 A, 600 V, Zündstrom 10 mA). T2 mit der Kühlfahne liegt am Abgang, T1 aller Triacs an der gemeinsamen Schiene „Ux hinter Sicherung und Messwiderstand“. Am Gate: 1 kΩ nach T1 (kein Zünden durch Störungen) und 120 Ω zum TLC5925.
- **Die Logik der Basis liegt auf Ux-Potential:** +5 V der Basis = gemeinsame Triac-Schiene (Netzbrücke NT1), GND liegt 5 V darunter. Der TLC5925 zieht je eingeschaltetem Kanal dauernd 19 mA Zündstrom aus dem Gate – dadurch schalten die Triacs auch die kleinen Ströme der 230-V-Antriebe (ca. 10 mA) sicher. Optokoppler je Kanal entfallen. **Auf der ganzen Grundplatine liegt im Betrieb Ventilspannung – auch an TLC5925, Messwandler und Wächter.**
- **Summenstrom:** Messwiderstand R3 (50 mΩ, 2512) in der Ux-Zuleitung, Abgriffe direkt an den Innenkanten. Zwei Differenzverstärker (MCP6002) um die halbe Versorgung herum: fein (Verstärkung 19,6 → ±2,5 A, 1,2 mA je Schritt) und grob (Verstärkung 5 → ±10 A, 4,9 mA je Schritt) an den beiden Eingängen des MCP3202. Gemessen wird verhältnisgleich zur Versorgung, der Nullpunkt wird bei ausgeschalteten Kanälen abgeglichen.
- **Ux fehlt:** wird über den Summenstrom erkannt (eingeschaltete Kanäle ohne Strom).
- **Netzteil HLK-2M05** auf der Unterseite, quer zwischen der Trennstufe U5 und der Klemme „NETZ“ (Ausgang links, Netzseite rechts, Frässchlitz dazwischen; seit v3.1, vorher stieß es an die Hutschiene) – das einzige Teil unten. Feinsicherung 0,5 A und Varistor davor, dahinter 100 µF, Ferritperle L1 und 22 µF. Sein Ausgang ist mit Ux verbunden (siehe oben); die Trennung zwischen L/N und Ux übernimmt das Netzteil.
- **SPI-Teilnehmer:** TLC5925 (12 Ausgänge), MCP3202. Alle hinter dem **ISO7762F** (4 hin: SCK, MOSI, CS_ADC, LATCH · 2 zurück: MISO, IRQ). Pinbelegung nach TI-Datenblatt (1 VCC1, 2–5 INA–IND, 6 OUTE, 7 OUTF, 8 GND1, 9 GND2, 10 INF, 11 INE, 12–15 OUTD–OUTA, 16 VCC2). **IRQ** meldet den Zustand von /OE zurück: low = Ausgänge freigegeben, high = Wächter hat abgeschaltet. Bestellt wird einheitlich der ISO7762**F** (Ruhepegel low, Designrichtlinie 13.12.2026): Fehlt der Front die Versorgung, sehen TLC5925 und Wächter low statt high – der Wächter schaltet trotzdem ab. Hat dagegen die Basis keine 230-V-Versorgung, meldet IRQ ebenfalls low; die Firmware erkennt diesen Fall am Messwandler (antwortet nicht bzw. liefert 0). Der Footprint hat innen gekürzte Pads, damit auf der Platine volle 8,0 mm zwischen den Padreihen bleiben.
- **Wächter:** Nexperia 74LVC1G123DP (TSSOP-8, Gehäuse SOT505-2; bis 23.12.2026 TI SN74LVC1G123DCTR im SM8) wird von der **fallenden Flanke** von LATCH nachgetriggert. Haltezeit t = K · R7 · C7 = 1 · 470 kΩ · 1 µF ≈ 0,47 s (Nexperia-Datenblatt: K ≈ 1 für Cext > 10 nF); mit Toleranz von C7 (±10 %, Abnahme des X5R-Kondensators bei 5 V) etwa 0,35–0,52 s. Fehlen die Impulse, sperrt er über 74LVC1G04 den /OE des TLC5925 → kein Zündstrom → alle Triacs gehen beim nächsten Nulldurchgang aus. Beim Einschalten ist /OE über 10 kΩ hochgezogen → alles aus.
- **KNX-Insel** (links): senkrechter Streifen am linken Rand mit X1 (genau unter X1 der Front, Pin 1 oben links) und darunter ein Block unten links mit 1-Wire-Klemme, KNX-Klemme und Seite 1 des Isolators. Unter X1 sitzen der 1-Wire-Schutz (U4, R6) und die Kennung R8 (10 kΩ); C9 sitzt oberhalb des Isolators.
- **Ux-Eingang** (rechts): Sicherung F1, Varistor RV1 und Messwiderstand R3 zwischen den Gate-Widerständen von Kanal 11 und 12, Differenzverstärker links daneben; Nx-Zuleitung am rechten Rand.
- **Trennung:** Verstärkt getrennt sind nur noch zwei Stellen: die **KNX-Insel** (8,0 mm zu allem anderen, Frässchlitz unter dem ISO7762F) und der **Netzteil-Eingang L/N** (6 mm als Regel, gemessen 6,4 mm; Frässchlitz unter dem Netzteil). Nx und die Abgänge haben 1,5 mm zur übrigen Basis (volle Ventilspannung, Funktionsisolierung), Ux-Zuleitung und Nx vor der Sicherung 2 mm (im Klemmenraster 1,6 mm). Regeln in `HZA12_Base.kicad_dru`, Nachmessung mit `gen/abstand.py`.
- **Bestückung einseitig:** alle SMD-Teile oben. Unten sitzt nur das Netzteil (vier Lötstifte).
- **Laststrompfade fest verlegt:** Ux/Nx-Zuleitung 1,0–1,5 mm, Sammelschienen 1,6–2,0 mm, Abgänge 1,2 mm.

## Frontplatine – Universal-Controllerfront (101 × 36 mm, `common/controllerfront/kicad`)
Seit v3.0 hat der HZA-12 keine eigene Frontplatine mehr; er nutzt die gemeinsame Front aller Geräte (4 Lagen). Kurzfassung:
- RP2040 + W25Q128 (16 MB), LDO 3,3 V aus VCC2 (5 V) der **NanoBCU V2** (Unterseite), Dioden gegen Rückspeisung über USB.
- **Servicefeld links:** PROG-LED, PROG-Taster, USB-C (stehend, nach vorne), BOOT, RESET, ESD-Schutz USBLC6.
- **14 RGB-Lichtpunkte** WS2812B-2020 in einer Kette (NETZ, HAND, Kanal 1–12), Pegelwandler 74AHCT125.
- **13 Taster** (Kanal 1–12, HAND) über 2 × 74HC165.
- **1-Wire-Master** DS2484 (I²C), Leitung über X1 zur Klemme auf der Basis.
- Busspannung und 5 V werden über Teiler am ADC gemessen; BASE_ID am ADC erkennt die Basis.
- Die Front ist **nur busversorgt**. Handbedienung geht nur mit Busspannung.

## Verbindung Front ↔ Basis (X1)
2 × 7 Pins, Raster 2,54 mm, Belegung nach [`common/controllerfront`](../common/controllerfront/README.md#3-verbinder-x1-front--basis). Seit v3.0 **direkt gesteckt**: Stiftleiste auf der Basis (Pin 1 bei x = 2,83 mm, y = 47,1 mm), Buchse auf der Unterseite der Front, Stapelabstand 24 mm (seit 14.12.2026, vorher 22). Kein Flachbandkabel mehr. Die Buchse der Front ist 8,5 mm hoch, deshalb braucht die Basis eine Stiftleiste mit **langen Stiften** (Stiftende 19–23 mm über der Platine); eine gewöhnliche Stiftleiste erreicht die Buchse nicht.

## Kanalschaltung (je Kanal identisch)
```
Ux ── F1 (4 A flink) ──┬── R3 50 mΩ ──┬──────────────── T1 ┐
                       │              │                    Triac BT137S-600E
            Varistor RV1          = +5 V der Logik         T2 ── Kanal-Klemme A ── Antrieb ── Kanal-Klemme N ── Nx
                       │              │        1 kΩ
Nx ────────────────────┘              └────────┴── Gate ── 120 Ω ── TLC5925 (zieht 19 mA nach GND = Ux − 5 V)
```
- Nur Wechselspannung: ein Triac sperrt erst im Nulldurchgang des Stroms.
- Der Zündstrom fließt dauernd, solange der Kanal ein ist (kein Impulsbetrieb) – nötig, weil 230-V-Antriebe weniger Strom ziehen als der Haltestrom des Triacs.
- Ein Kurzschluss wird nicht im Kanal abgeschaltet. Die flinke Sicherung F1 (Schmelzintegral 6,7 A²s) löst aus, bevor der Triac (21 A²s) Schaden nimmt; die Firmware nimmt bei Überstrom den Zündstrom weg (wirkt nach spätestens 10 ms).

## Diagnose
| Fehler | Erkennung |
|---|---|
| Überlast/Kurzschluss | Summenstrom über dem Grenzwert → Kanal sofort aus, Störung melden; bei hartem Kurzschluss löst F1 aus (danach „Ux fehlt“) |
| Antrieb fehlt | Kanal eingeschaltet, Summenstrom ändert sich nicht |
| Ux fehlt | kein Kanal zieht Strom, obwohl Kanäle eingeschaltet sind (Sammelmeldung) |
| 230-V-Netzteil fehlt | Basis antwortet nicht am SPI (MISO bleibt fest), NETZ-Lichtpunkt rot |
| Front/Firmware hängt | Wächter schaltet alle Ausgänge stromlos |

Die Firmware schaltet Kanäle für die Messung zeitversetzt (Raster 100 ms), damit jeder Kanal einzeln bewertet werden kann.

## Belastbarkeit (Richtwerte für das Muster)
| Größe | Wert | Grund |
|---|---|---|
| Strom je Kanal, dauernd | 0,5 A | ca. 0,6 W im Triac, Kühlung nur über die Lötfläche |
| Summe aller Kanäle | 3 A dauernd, 4 A kurz | Sicherung F1 4 A flink, Erwärmung im 6-TE-Gehäuse |
| Mindeststrom je Kanal | keiner | Zündstrom liegt dauernd an |
| Antriebe je Kanal | 230 V: bis 4 Stück · 24 V: 1–2 Stück | 24-V-Antriebe ziehen kalt bis 2 min lang bis 0,3 A |
| Vorsicherung | Leitungsschutzschalter B6 oder B10 | F1 hat nur 40 A Ausschaltvermögen |

Typische Antriebe (1–2 W) erzeugen im Triac nur 10–100 mW. Die Firmware schaltet Kanäle zeitversetzt ein, damit sich die Einschaltströme der 24-V-Antriebe nicht addieren.
