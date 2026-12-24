# Hardware HZA-12 (Grundplatine v4.0, 8 TE)

Aufbau nach der [Designrichtlinie der OpenKNX-Familie](../common/designrichtlinie.md): **ein** Controller (RP2040) auf der gemeinsamen [Controllerfront](../common/controllerfront/README.md). Die Grundplatine hat keinen eigenen Mikrocontroller und seit v4.0 auch kein Netzteil.

> Der frühere Entwurf v3.1 (6 TE, Logik auf Netzpotential, Netzteil HLK-2M05, Isolator ISO7762) liegt mit Vermerk in [`archiv/v3.1-6TE/`](../archiv/v3.1-6TE/README.md).

## Eckdaten

| | |
|---|---|
| Kanäle | 12 Ausgänge für thermoelektrische Stellantriebe (stromlos zu oder stromlos offen) |
| Antriebsspannung | 230 V AC **oder** 24 V AC (nur Wechselspannung), gemeinsam für alle Kanäle, Klemme „ANTRIEBE“ unten rechts: L L N N, durchbrückbar |
| Strom je Kanal | bis 0,5 A dauernd (typ. Stellantrieb 1–3 W, Einschaltstrom bis ca. 300 mA) |
| Strom gesamt | Feinsicherung 5 × 20 mm **2 A flink** (Littelfuse 0216002.MXP, Ausschaltvermögen 1500 A) |
| Schaltelement | je Kanal Triac BT137S-600D mit Optotriac MOC3063 (Nullspannungsschalter), geräuschlos, verschleißfrei, PWM-fähig |
| Kurzschlussschutz | Feinsicherung (Schmelzintegral 1,9 A²s, Triac 21 A²s) und Abschaltung durch die Firmware über die Strommessung |
| Diagnose | Summenstrom über Stromwandler ZMCT103C (zwei Bereiche) → Überlast, Kurzschluss, Antrieb fehlt, durchgeschlagener Triac, Antriebsspannung fehlt |
| Ausfallzustand | Wächter auf der Basis: bleiben die Übernahme-Impulse der Front aus (Absturz, Busausfall, Front gezogen), gehen alle LEDs der Optokoppler aus → alle Ausgänge stromlos |
| Fühler | 1-Wire (GND/DQ/3,3 V), z. B. DS18B20 an Vor- und Rücklauf, DS2484 auf der Front |
| Versorgung | Front **und** Basis aus dem KNX-Bus (NanoBCU V2, 5 V an VCC2), wie bei MDT und Gira |
| Bedienung | je Kanal Taster + RGB-Lichtpunkt, dazu NETZ, HAND, PROG-Taster + LED |
| Gehäuse | **8 TE** (140 × 90 mm), Front 6 TE ganz links (wie beim Schaltaktor), Hutschiene oder Aufputz |

## Ansicht von vorne (eingebaut)
```
 oben   [1 N 2 N 3 N 4 N] [5 N 6 N 7 N 8 N] [9 N 10 N 11 N 12 N]   ← 3 × WAGO 2604-1108, je Kanal Ventil + N
        ┌──────────────────────────────────────────────────────────┐
 Front  │ PROG  ● 1  ● 2  …  ● 12   ● NETZ                           │
        │ USB-C  ▢    ▢       ▢     ● HAND ▢                         │
        └──────────────────────────────────────────────────────────┘
 unten  [1-Wire] [KNX]                                  [L L N N]     ← Fühler, Bus, Antriebsspannung
```

## Grundplatine (136 × 86 mm, 2 Lagen, `leistung/`)
- **Klemmen oben:** 3 × WAGO 2604-1108 (Raster 5 mm, 4 kV/320 V), je Kanal „Ventil“ (geschalteter Ausgang) und „N“. Alle N-Klemmen hängen an einer N-Schiene auf der Unterseite zwischen den Lötstiftreihen.
- **Klemmen unten:** links 1-Wire (WAGO 2601-1103) und KNX-Busklemme (wie v3.x, Schutzkleinspannung), rechts WAGO 2604-1104 „L L N N“ für die Antriebsspannung, zum Durchbrücken auf den nächsten Aktor.
- **Eingang (unten rechts):** L → Feinsicherung F1 (zwei Clips Littelfuse 01000056Z) → Primärdraht durch den Stromwandler TR1 → L-Schiene der Triacs. Varistor RV1 (10D431K) zwischen L hinter dem Wandler und N.
- **Je Kanal:** Triac BT137S-600D (DPAK, 600 V, 8 A, Gate 5 mA): T1 an der L-Schiene (Unterseite, über eine Durchkontaktierung je Kanal), T2/Kühlfahne am Ventil. Optotriac MOC3063: Ausgang zwischen Gate und – über 330 Ω – dem Ventil, 1 kΩ zwischen Gate und T1. Der MOC3063 zündet im Nulldurchgang; das klappt bei 230 V und 24 V AC. Fließt zu wenig Strom zum Einrasten des Triacs (230-V-Antriebe ziehen nur wenige mA), trägt der Optotriac den Strom selbst.
- **Ansteuerung:** TLC5925 an 3,3 V, je Ausgang eine Konstantstrom-Senke 6 mA durch die LED des Optokopplers (Anode an +5 V von der NanoBCU, R1 = 3 kΩ). Alle 12 eingeschaltet: 72 mA aus 5 V.
- **Wächter:** 74LVC1G123 (SM8/DCT, C123302), nachgetriggert von der fallenden Flanke an LATCH (ca. 0,5 s). Fehlen die Impulse, sperrt er über 74LVC1G04 den /OE des TLC5925 → keine LED → alle Triacs gehen im nächsten Nulldurchgang aus. Beim Einschalten zieht R2 /OE hoch → alles aus. /OE geht als IRQ an die Front zurück (low = freigegeben).
- **Strommessung:** Stromwandler ZMCT103C (1000:1, 4,5 kV). Der Primärdraht (isoliert, 1,5 mm², z. B. H07V-K) wird **von Hand** durch das Loch geführt und vor und hinter dem Wandler eingelötet. Sekundär: Bürde 200 Ω (0,2 V/A) um 1,65 V (Teiler + Spannungsfolger), ESD-Diode als Begrenzung; grob direkt (0,2 V/A, ±8 A Spitze, 4 mA je Schritt), fein mit Verstärkung 48 (9,6 V/A, ±170 mA Spitze, 0,08 mA je Schritt). MCP3202 an 3,3 V, SPI über X1.
- **SPI-Teilnehmer:** TLC5925 und MCP3202 wie bisher an SCK/MOSI/MISO, LATCH und CS_ADC – direkt, ohne Isolator.
- **Kennung:** 10 kΩ an X1.14 (Heizungsaktor, 1,65 V), unverändert.
- **Bestückung einseitig:** alle SMD-Teile oben. Bedrahtet: Klemmen, Sicherungsclips, Stromwandler, Varistor, X1, KNX-Klemme.

## Trennung Netz ↔ Schutzkleinspannung
| Stelle | Ausführung |
|---|---|
| Platine allgemein | 6,4 mm zwischen allen Netzteilen (L, N, Ventile, Gates) und der Schutzkleinspannung, als Regel in `HZA12_Base.kicad_dru`, gemessen mit `gen/abstand.py`: 6,45 mm |
| Optokoppler | MOC3063 (5 kV), Lötflächen der Reihen 6,16 mm auseinander, gefräster Schlitz 9 × 1 mm dazwischen → Kriechweg über 7 mm |
| Stromwandler | ZMCT103C (4,5 kV). Lötaugen des Primärdrahts 10 mm von den Sekundärstiften; die Sekundärleitung läuft unter dem Wandler in einem 6,7 mm breiten Streifen zwischen den Lötaugen |
| Lagenwechsel | Die L-Zuleitung läuft am rechten Rand auf der **Unterseite** unter der LED-Seite der Kanäle 10–12 hindurch; dazwischen liegen 1,6 mm FR4 (feste Isolierung) |
| Netz untereinander | L ↔ N 2 mm (gemessen 2,10 mm), Ventil ↔ Ventil, Ventil ↔ N und Ventil ↔ L je 1,5 mm (gemessen 1,55–2,10 mm) |

## Verbindung Front ↔ Basis (X1)
2 × 7 Pins, Raster 2,54 mm, Belegung nach [`common/controllerfront`](../common/controllerfront/README.md#3-verbinder-x1-front--basis), direkt gesteckt (Pin 1 bei x = 2,83 mm, y = 47,1 mm, wie v3.x). Stiftleiste mit **langen Stiften** (Stiftende 19–23 mm über der Platine), Stapelabstand 24 mm. Neu: Pin 12 (IRQ) ist direkt /OE des TLC5925, Pin 5 (+5 V) versorgt die LEDs der Optokoppler.

## Kanalschaltung (je Kanal identisch)
```
L ── F1 2 A flink ── TR1 (Primärdraht) ──┬───────────────────────── T1 ┐
                                          │                            Triac BT137S-600D
                                     RV1 10D431K           1 kΩ        G ───── MOC3063 Pin 4
                                          │          T1 ───/\/\── G    │
N ────────────────────────────────────────┘                            T2 ── Ventil ── Antrieb ── N (eigene Klemme)
                                                                         └── 330 Ω ── MOC3063 Pin 6
+5 V ── MOC3063 Pin 1 (LED) Pin 2 ── TLC5925 (6 mA Senke)
```
- Nur Wechselspannung: ein Triac sperrt erst im Nulldurchgang des Stroms. Gleichspannung (24 V DC) geht nicht.
- Ausschalten wirkt im nächsten Nulldurchgang (höchstens 10 ms).
- Snubber entfallen: thermische Stellantriebe sind ohmsche Lasten.

## Diagnose
| Fehler | Erkennung |
|---|---|
| Überlast/Kurzschluss | Summenstrom über 1,8 A (Effektivwert) oder 6 A (Spitze) → zuletzt geschalteter bzw. alle Kanäle aus, Störung melden; bei hartem Kurzschluss löst F1 aus |
| Antrieb fehlt / Ader gebrochen / Heizelement durch | beim Einschalten eines Kanals steigt der Summenstrom nicht (unter 3 mA) |
| Triac durchgeschlagen | Strom fließt, obwohl alle Kanäle aus sind (geplant, siehe offene Punkte) |
| Antriebsspannung fehlt / Sicherung ausgelöst | eingeschaltete Kanäle ziehen keinen Strom |
| Front/Firmware hängt | Wächter schaltet alle Ausgänge stromlos |
| Ventil öffnet nicht (klemmt) | über den Rücklauffühler: Temperatur steigt nach dem Öffnen nicht (geplant, siehe offene Punkte) |

## Belastbarkeit (Richtwerte für das Muster)
| Größe | Wert | Grund |
|---|---|---|
| Strom je Kanal, dauernd | 0,5 A | ca. 0,6 W im Triac, Kühlung über die Lötfläche |
| Summe aller Kanäle | 1,6 A dauernd | Feinsicherung 2 A flink |
| Antriebe je Kanal | 230 V: bis 4 Stück · 24 V: 1–2 Stück | 24-V-Antriebe ziehen kalt bis 2 min lang bis 0,3 A; die Firmware schaltet zeitversetzt ein |
| Vorsicherung | Leitungsschutzschalter B6 oder B10 | wie bei MDT |
| Busstrom | ca. 72 mA aus 5 V zusätzlich, wenn alle 12 Kanäle ein sind | LEDs der Optokoppler, siehe offene Punkte |
