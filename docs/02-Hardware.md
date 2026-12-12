# Hardware HZA-12

## Eckdaten

| | |
|---|---|
| Kanäle | 12 Ausgänge für thermoelektrische Stellantriebe (stromlos zu oder stromlos offen) |
| Lastspannung Ux | 24 V AC/DC **oder** 230 V AC, gemeinsam für alle Kanäle (eigene Klemme Ux/Nx) |
| Strom je Kanal | bis 0,5 A Dauerstrom (typ. Stellantrieb 1–3 W, Einschaltstrom bis ca. 300 mA) |
| Strom gesamt | 4 A (Sicherung TR5 4 A träge) |
| Schaltelement | Halbleiter (MOSFET hinter Gleichrichterbrücke), geräuschlos, verschleißfrei, für PWM geeignet |
| Kurzschlussschutz | je Kanal, selbsthaltende Abschaltung bei ca. 1,2 A, Rücksetzen durch Aus-/Einschalten |
| Diagnose | Gesamtstrommessung (ACS724, galvanisch getrennt) → Überlast, Kurzschluss, „Antrieb fehlt“; Erkennung „Ux fehlt“ |
| Fühler | 1-Wire-Eingang (GND/DQ/VDD) z. B. für DS18B20 als Vor- und Rücklauffühler, DS2484-Master |
| Versorgung Elektronik | KNX (NanoBCU) + 230 V über eigenes Netzteil HLK-2M05 (Klemmen L L N N) |
| Bedienung | je Kanal 1 Taster + 2 RGB-LEDs (Status / Störung), PROG-Taster + LED |
| Firmware-Update | USB-C (am Buckel oben, unter der Magnetkappe) |
| Gehäuse | 6 TE (106 × 90 × 60,5 mm), Hutschiene oder Aufputz, 3D-Druck |

## Aufbau

**Basisplatine (101 × 86 mm)** – Netzspannungsseite und Leistungsteil
- Klemmen oben (WAGO 2601, 0°-Einführung): Ux, Nx und 2 × 12-polig (je Kanal A und N).
- Je Kanal: Brückengleichrichter ABS10 → MOSFET IPN60R600P7S (600 V), angesteuert über einen Photovoltaik-Treiber TLP3910 (5 kV, verstärkt isoliert). Strombegrenzung mit 0,47-Ω-Shunt und BC847BPN-Selbsthalteschaltung, 15-V-Z-Diode am Gate.
- Ux-Überwachung über Optokoppler LTV-814S mit Konstantstromquelle (funktioniert von 24 V bis 230 V).
- Strommessung des Summenstroms mit ACS724 (Hall-Sensor, verstärkte Isolierung).
- Klemmen unten: L L N N (Netzteil) und 1-Wire (GND/DQ/VDD).
- Kleinspannungsteil (SELV): TLC5925 (Ansteuerung der 12 Treiber-LEDs, OE-Pull-up → beim Start alles aus), DS2484 + ESD-Schutz, Netzteil 5 V.
- Trennung Netz ↔ SELV: ≥ 6,4 mm Luft-/Kriechstrecke, Frässchlitze unter Optokopplern, ACS724 und Netzteil. Eigene DRC-Regel in der Projektdatei.

**Frontplatine (101 × 43 mm)** – Logik und Bedienung
- **Seeed XIAO RP2040** als MCU-Modul (statt diskretem RP2040, siehe Abschnitt 6).
- NanoBCU V2 (OpenKNX) auf der Unterseite, KNX-Busklemme am unteren Rand.
- 24 adressierbare RGB-LEDs WS2812B-2020 (2 je Kanal, eine Datenleitung, Pegelwandler 74AHCT1G125).
- 12 Kanaltaster + PROG über I²C-Portexpander PCA9555 (interne Pull-ups), dazu Statuseingänge (Ux vorhanden, 5 V ok, BCU-SAVE).
- Verbindung zur Basis: 16-poliges Flachbandkabel (Belegung siehe unten).

### XIAO-Belegung
| Pin | GPIO | Funktion |
|---|---|---|
| D0 | GP26 (ADC) | I_SENSE (Summenstrom) |
| D1 | GP27 | LATCH TLC5925 |
| D2 | GP28 | PROG-LED |
| D3 | GP29 | SSR_OE_N (Ausgänge freigeben, low-aktiv) |
| D4/D5 | GP6/GP7 | I²C SDA/SCL (PCA9555 0x20, DS2484 0x18) |
| D6/D7 | GP0/GP1 | UART zur NanoBCU |
| D8 | GP2 | SCK |
| D9 | GP4 | WS2812-Daten |
| D10 | GP3 | Daten zum TLC5925 (Basis) |
| 5V | – | Diode-ODER aus 5 V Netzteil und NanoBCU-5 V |

### Flachbandkabel Front ↔ Basis (J5)
1,2 +5 V · 3,4 GND · 5 +3V3 · 6 GND · 7 SCK · 8 SDO (Daten TLC) · 9 LATCH · 10 SSR_OE_N · 11 SUPPLY_SENSE · 12 I_SENSE · 13,14 GND · 15 SDA · 16 SCL

## Kanalschaltung (je Kanal identisch)
```
Kanal-Klemme A ──┐                          ┌── Ux (über Sicherung F1, gemeinsam)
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
| Überlast/Kurzschluss | Summenstrom (ACS724) steigt beim Einschalten eines Kanals über Grenzwert bzw. fällt durch Selbsthaltung auf 0 |
| Antrieb fehlt | Kanal eingeschaltet, Summenstrom ändert sich nicht |
| Ux fehlt | Optokoppler LTV-814S meldet keine Spannung |
| 230-V-Netzteil fehlt | 5-V-Überwachung am Portexpander |

Die Firmware schaltet Kanäle für die Messung zeitversetzt (Raster 100 ms), damit jeder Kanal einzeln bewertet werden kann.
