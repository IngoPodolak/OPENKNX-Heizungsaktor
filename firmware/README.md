# Firmware

**Zum Testen des ersten Musters:** [`testfirmware/`](testfirmware/) – fertige Datei `hza12_test.uf2`, ohne KNX (Taster, Lichtpunkte, Kanäle, Strommessung, Wächter, 1-Wire).

**KNX-Firmware (OpenKNX):** [`openknx/`](openknx/) – Fassung 0.6 mit ETS-Applikation, Raumtemperaturregelung (OpenKNX ClimateControl), 1-Wire-Fühlern und hydraulischem Abgleich; fertiges Paket [`release/HZA-12-Heizungsaktor-0.6.2.zip`](release/HZA-12-Heizungsaktor-0.6.2.zip) (Firmware 0.6.2 für die Grundplatine v4.0, 8 TE). Gebaut und simuliert, auf dem Gerät noch nicht erprobt. Funktionen, Objekte und Bedienung stehen in [`openknx/README.md`](openknx/README.md).

## Regeln für die Basis (Grundplatine v4.0, Optokoppler + Triac)
1. **LATCH ruht auf low.** Der TLC5925 ist bei LATCH = high durchlässig – also erst 16 Bit schieben, dann LATCH kurz auf high und wieder auf low. Die fallende Flanke triggert den Wächter.
2. **Vor jedem LATCH-Impuls das Ausgangswort neu schieben.** Der Messwandler hängt an denselben Leitungen (SCK/MOSI); seine Abfragen laufen auch durch das Schieberegister des TLC5925.
3. **Wächter:** mindestens alle 200 ms einen LATCH-Impuls (Monoflop ca. 0,5 s). Nach einem Neustart den ersten Impuls erst senden, wenn das Ausgangswort stimmt.
4. **IRQ (X1 Pin 12)** = /OE des TLC5925: low = Ausgänge freigegeben; high = Wächter hat abgeschaltet. Die Basis hängt seit v4.0 am Bus (kein Netzteil, kein Isolator); der Messwandler antwortet deshalb auch ohne Antriebsspannung mit der Ruhelage um 2048. Ohne gesteckte Basis liest die Front 4095, ein defekter Wandler liefert 0. „Basis bereit“ heißt: IRQ low **und** Messwandler antwortet glaubhaft. Beide Firmwares prüfen das so.
5. **Ein Kanal ist ein, solange sein Bit gesetzt ist** (LED des Optokopplers leuchtet, der Optotriac zündet im Nulldurchgang). Ausschalten wirkt im nächsten Nulldurchgang, also nach höchstens 10 ms.
6. **Einschalten staffeln:** höchstens ein Kanal je 100 ms; bei 24-V-Antrieben (kalt bis 0,3 A für bis zu 2 min) die Summe unter 1,6 A halten (Feinsicherung 2 A flink) – notfalls Kanäle nacheinander aufheizen.
7. **Strommessung:** Stromwandler ZMCT103C 1000:1 mit Bürde 200 Ohm. MCP3202 (3,3 V) Kanal 0 = fein (9,6 V/A, ±170 mA Spitze, 0,08 mA je Schritt), Kanal 1 = grob (0,2 V/A, ±8 A Spitze, 4 mA je Schritt), beide um 1,65 V (Rohwert ca. 2048). Nullpunkt bei ausgeschalteten Kanälen merken, dann Effektivwert über mindestens 40 ms (zwei Netzperioden) bilden. „Antrieb fehlt“: Änderung des Summenstroms beim Schalten eines Kanals kleiner als ca. 3 mA.
8. **Überstrom:** Effektivwert über 1,8 A oder Spitzenwert im groben Bereich über 6 A → zuletzt eingeschalteten Kanal sofort aus, Störung melden, höchstens drei Versuche im Abstand von 1 s. Fließt danach bei eingeschalteten Kanälen gar kein Strom mehr, hat die Sicherung ausgelöst („Antriebsspannung fehlt“).
9. **Busausfall (SAVE der NanoBCU):** Lichtpunkte sofort aus, Zustand sichern. Helligkeit der RGB-Kette begrenzen, damit die Busstromaufnahme unter 15 mA bleibt.
