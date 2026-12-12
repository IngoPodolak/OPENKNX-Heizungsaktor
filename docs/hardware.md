# Hardware HZA-12 (v1.1)

Aufbau nach der [Designrichtlinie der OpenKNX-Familie, 4. Fassung](openknx-designrichtlinie.md): **ein** Controller (RP2040) auf der gemeinsamen [Controllerfront](../common/controllerfront/README.md), die Basis hat keinen eigenen Mikrocontroller.

## Eckdaten

| | |
|---|---|
| Kanäle | 12 Ausgänge für thermoelektrische Stellantriebe (stromlos zu oder stromlos offen) |
| Lastspannung Ux | 24 V AC/DC **oder** 230 V AC, gemeinsam für alle Kanäle (Klemmen Ux Ux Nx Nx unten, durchbrückbar) |
| Strom je Kanal | bis 0,5 A Dauerstrom (typ. Stellantrieb 1–3 W, Einschaltstrom bis ca. 300 mA) |
| Strom gesamt | 4 A (Sicherung TR5 4 A träge) |
| Schaltelement | Halbleiter (MOSFET hinter Gleichrichterbrücke), geräuschlos, verschleißfrei, für PWM geeignet |
| Kurzschlussschutz | je Kanal, selbsthaltende Abschaltung bei ca. 1,2 A |
| Diagnose | Summenstrommessung (ACS724, verstärkt isoliert) → Überlast, Kurzschluss, „Antrieb fehlt“, „Ux fehlt“ |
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
 unten  [Ux Ux Nx Nx] [L L N N]            [KNX] [1-Wire]   ← Einspeisung von LS/FI, Bus, Fühler
```

## Basisplatine (101 × 86 mm, `leistung/`)
- **Klemmen oben** (WAGO 2601, 2 × 12-polig): je Kanal A (geschaltet) und N.
- **Klemmen unten:** Ux Ux Nx Nx (Ventilspannung, durchbrückbar), L L N N (Versorgung Netzteil, durchbrückbar), KNX-Busklemme, 1-Wire (GND/DQ/3,3 V).
- **Je Kanal:** Brückengleichrichter ABS10 → MOSFET IPN60R600P7S (600 V), angesteuert über einen Photovoltaik-Treiber TLP3910 (5 kV, verstärkt isoliert). Strombegrenzung mit 0,47-Ω-Shunt und BC847BPN-Selbsthaltung, 15-V-Z-Diode am Gate. Die Treiber-LED hängt zwischen +5 V und einem Ausgang des TLC5925 (Konstantstrom, kein Vorwiderstand).
- **Summenstrom:** ACS724 in der Ux-Zuleitung → Messwandler MCP3202 (SPI). Kanal 0 = Ausgang des ACS724 (Bandbreite über den Filterkondensator am ACS724), Kanal 1 frei (auf GND).
- **Ux fehlt:** wird über den Summenstrom erkannt (eingeschalteter Kanal ohne Strom an allen Kanälen). Der Ux-Optokoppler der v1.0 entfällt – er war mit 8 mm Abstand nicht unterzubringen.
- **Netzteil HLK-2M05** auf der Unterseite (Rückseite), Feinsicherung 0,5 A und Varistor davor.
- **SPI-Teilnehmer:** TLC5925 (12 Ausgänge), MCP3202. Alle hinter dem **ISO7762** (4 hin: SCK, MOSI, CS_ADC, LATCH · 2 zurück: MISO, IRQ).
- **Wächter:** 74LVC1G123 wird von LATCH nachgetriggert (ca. 0,5 s). Fehlen die Impulse, sperrt er über 74LVC1G04 den /OE des TLC5925 → alle Kanäle aus. Beim Einschalten ist /OE über 10 kΩ hochgezogen → alles aus.
- **KNX-Insel** (unten rechts): KNX-Klemme, X1 zur Front, 1-Wire-Klemme mit ESD-Schutz, BASE_ID-Widerstand 10 kΩ.
- **Trennung:** 8 mm Luft-/Kriechstrecke zwischen Netz/Ux und Kleinspannung (eigene DRC-Regeln in `HZA12_Base.kicad_dru`), 4 mm zwischen L/N und Ux, 2 mm zwischen Basis-Kleinspannung und KNX-Seite; Frässchlitze unter TLP3910, ACS724, Netzteil und ISO7762.
- **Bestückung beidseitig:** HLK-2M05 sowie MCP3202, Wächter (74LVC1G123 mit R7/C7) und C9 liegen auf der Unterseite.

## Frontplatine (101 × 43 mm, `front/`) – Controllerfront
- RP2040 + W25Q128 (16 MB), LDO 3,3 V aus VCC2 (5 V) der **NanoBCU V2** (Unterseite).
- **Servicefeld links:** PROG-LED, PROG-Taster, USB-C (stehend, nach vorne), BOOT, RESET, ESD-Schutz USBLC6.
- **14 RGB-Lichtpunkte** WS2812B-2020 in einer Kette (NETZ, HAND, Kanal 1–12), Pegelwandler 74AHCT125.
- Stützkondensatoren links und oberhalb des RP2040 (C42–C44, C48, C49) auf der Unterseite, damit die GPIO- und QSPI-Leitungen oben Platz haben.
- **13 Taster** (Kanal 1–12, HAND) über 2 × 74HC165.
- **1-Wire-Master** DS2484 (I²C), Leitung über X1 zur Klemme auf der Basis.
- Busspannung und 5 V werden über Teiler am ADC gemessen; BASE_ID am ADC erkennt die Basis.
- Die Front ist **nur busversorgt**. Handbedienung geht nur mit Busspannung.

## Verbindung Front ↔ Basis (X1)
2 × 7 Pins, Raster 2,54 mm, Belegung nach [`common/controllerfront`](../common/controllerfront/README.md#3-verbinder-x1-front--basis). Beim HZA-12 sitzen die Stecker nicht übereinander: Verbindung über ein **14-poliges Flachbandkabel mit IDC-Buchsen, ca. 45 mm**.

## Kanalschaltung (je Kanal identisch)
```
Kanal-Klemme A ──┐                          ┌── Ux (über Sicherung F1 und ACS724, gemeinsam)
                 ~  Gleichrichter ABS10  ~──┘
                 + ──────── IPN60R600P7S Drain
                 − ── 0,47 Ω ── Source        Gate ◄── TLP3910 (Photovoltaik-Treiber, 5 kV)
                         └─ BC847BPN-Selbsthaltung: > ca. 1,2 A → Gate kurzgeschlossen
Kanal-Klemme N ── Nx (gemeinsam)
```
- Der Ausgang ist bidirektional (AC und DC), weil der MOSFET hinter der Brücke sitzt.
- Der Treiber liefert die Gate-Spannung potentialfrei – kein Hilfsnetzteil auf der Netzseite nötig.
- Abschaltung bei Kurzschluss hält, bis die Treiber-LED aus- und wieder eingeschaltet wird (Firmware: automatischer Wiederholversuch mit Pause).

## Diagnose
| Fehler | Erkennung |
|---|---|
| Überlast/Kurzschluss | Summenstrom steigt beim Einschalten eines Kanals über den Grenzwert bzw. fällt durch die Selbsthaltung auf 0 |
| Antrieb fehlt | Kanal eingeschaltet, Summenstrom ändert sich nicht |
| Ux fehlt | kein Kanal zieht Strom, obwohl Kanäle eingeschaltet sind (Sammelmeldung) |
| 230-V-Netzteil fehlt | Basis antwortet nicht am SPI (MISO bleibt fest), NETZ-Lichtpunkt rot |
| Front/Firmware hängt | Wächter schaltet alle Ausgänge stromlos |

Die Firmware schaltet Kanäle für die Messung zeitversetzt (Raster 100 ms), damit jeder Kanal einzeln bewertet werden kann.
