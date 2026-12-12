# Firmware

Folgt. Nach der Designrichtlinie (4. Fassung) gibt es **eine** Firmware, sie läuft auf dem RP2040 der Controllerfront:
- OpenKNX-Stack (OGM-Common) mit NanoBCU, ETS-Applikation Heizungsaktor (siehe `docs/konzept.md`). Ein fertiges OpenKNX-Modul für Heizungsaktoren ist nicht bekannt – die Kanallogik (PWM, Ventilschutz, Diagnose) wird ein eigenes Modul; Logik- und 1-Wire-Modul können übernommen werden.
- PWM der Stellantriebe in Software (Zykluszeit Minuten, Raster 100 ms), Kanäle zeitversetzt für die Diagnose.
- Anzeige über die RGB-Kette (14 Lichtpunkte), Taster über 2 × 74HC165, 1-Wire über DS2484 (kompatibel zum OpenKNX-OneWire-Modul).
- Basiserkennung über BASE_ID (10 kΩ = Heizungsaktor).

## Regeln für die Basis (aus der Hardware-Durchsicht v1.2)
1. **LATCH ruht auf low.** Der TLC5925 ist bei LATCH = high durchlässig – also erst 16 Bit schieben, dann LATCH kurz auf high und wieder auf low. Die fallende Flanke triggert den Wächter.
2. **Vor jedem LATCH-Impuls das Ausgangswort neu schieben.** Der Messwandler hängt an denselben Leitungen (SCK/MOSI); seine Abfragen laufen auch durch das Schieberegister des TLC5925.
3. **Wächter:** mindestens alle 200 ms einen LATCH-Impuls (Monoflop ca. 0,5 s). Nach einem Neustart den ersten Impuls erst senden, wenn das Ausgangswort stimmt.
4. **IRQ (X1 Pin 12)** = Rückmeldung von /OE: low = Ausgänge freigegeben; high = Wächter hat abgeschaltet oder die Basis hat keine 230 V. Damit lässt sich „Netzteil fehlt“ sofort anzeigen.
5. **Einschalten staffeln:** höchstens ein Kanal je 100 ms; bei 24-V-Antrieben (Einschaltstrom bis 0,3 A für bis zu 2 min) die Summe unter 3 A halten.
6. **Strommessung:** ACS724 ±12 A an 12 Bit ≈ 11 mA je Schritt, Rauschen ca. 5 mA. Effektivwert über mindestens 40 ms (zwei Netzperioden) bilden und für „Antrieb fehlt“ die Änderung beim Schalten über mehrere Messungen mitteln – ein einzelner 230-V-Antrieb (ca. 5–10 mA im Dauerbetrieb) liegt an der Auflösungsgrenze und ist am sichersten am Einschaltstrom zu erkennen.
7. **Kurzschluss:** Hat die Selbsthaltung eines Kanals ausgelöst (Strom fällt auf 0), Kanal 1 s ausschalten, höchstens dreimal neu versuchen, dann Störung melden.
8. **Busausfall (SAVE der NanoBCU):** Lichtpunkte sofort aus, Zustand sichern. Helligkeit der RGB-Kette begrenzen (alle 14 weiß nur gedimmt), damit die Busstromaufnahme unter 15 mA bleibt.
