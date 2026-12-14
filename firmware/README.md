# Firmware

**Zum Testen des ersten Musters:** [`testfirmware/`](testfirmware/) – fertige Datei `hza12_test.uf2`, ohne KNX (Taster, Lichtpunkte, Kanäle, Strommessung, Wächter, 1-Wire).

**KNX-Firmware (OpenKNX):** [`openknx/`](openknx/) – Fassung 0.6 mit ETS-Applikation, Raumtemperaturregelung (OpenKNX ClimateControl), 1-Wire-Fühlern und hydraulischem Abgleich; fertiges Paket [`release/HZA-12-Heizungsaktor-0.6.0.zip`](release/HZA-12-Heizungsaktor-0.6.0.zip). Gebaut und simuliert, auf dem Gerät noch nicht erprobt. Funktionen, Objekte und Bedienung stehen in [`openknx/README.md`](openknx/README.md).

## Regeln für die Basis (Hardware v2.0, Triac)
1. **LATCH ruht auf low.** Der TLC5925 ist bei LATCH = high durchlässig – also erst 16 Bit schieben, dann LATCH kurz auf high und wieder auf low. Die fallende Flanke triggert den Wächter.
2. **Vor jedem LATCH-Impuls das Ausgangswort neu schieben.** Der Messwandler hängt an denselben Leitungen (SCK/MOSI); seine Abfragen laufen auch durch das Schieberegister des TLC5925.
3. **Wächter:** mindestens alle 200 ms einen LATCH-Impuls (Monoflop ca. 0,5 s). Nach einem Neustart den ersten Impuls erst senden, wenn das Ausgangswort stimmt.
4. **IRQ (X1 Pin 12)** = Rückmeldung von /OE: low = Ausgänge freigegeben; high = Wächter hat abgeschaltet. **Achtung ISO7762F (seit v3.0):** Hat die Basis keine 230 V, liegt IRQ ebenfalls auf low und MISO auch – der Messwandler liefert dann genau 0 (ohne gesteckte Basis 4095) statt der Ruhelage um 2048. „Basis bereit“ heißt deshalb: IRQ low **und** Messwandler antwortet glaubhaft. Beide Firmwares prüfen das so.
5. **Ein Kanal ist ein, solange sein Bit gesetzt ist** (Zündstrom fließt dauernd). Ausschalten wirkt im nächsten Nulldurchgang, also nach höchstens 10 ms.
6. **Einschalten staffeln:** höchstens ein Kanal je 100 ms; bei 24-V-Antrieben (kalt bis 0,3 A für bis zu 2 min) die Summe unter 3 A halten – notfalls Kanäle nacheinander aufheizen.
7. **Strommessung:** MCP3202 Kanal 0 = fein (0,98 V/A, ±2,5 A, 1,2 mA je Schritt), Kanal 1 = grob (0,25 V/A, ±10 A, 4,9 mA je Schritt), beide um die halbe Versorgung (Rohwert ca. 2048). Nullpunkt bei ausgeschalteten Kanälen merken, dann Effektivwert über mindestens 40 ms (zwei Netzperioden) bilden. „Antrieb fehlt“: Änderung des Summenstroms beim Schalten eines Kanals kleiner als ca. 3 mA.
8. **Überstrom:** Effektivwert über 3,5 A oder Spitzenwert im groben Bereich über 8 A → zuletzt eingeschalteten Kanal sofort aus, Störung melden, höchstens drei Versuche im Abstand von 1 s. Fließt danach bei eingeschalteten Kanälen gar kein Strom mehr, hat die Sicherung ausgelöst („Ux fehlt“).
9. **Busausfall (SAVE der NanoBCU):** Lichtpunkte sofort aus, Zustand sichern. Helligkeit der RGB-Kette begrenzen, damit die Busstromaufnahme unter 15 mA bleibt.
