# Firmware

Folgt. Nach der Designrichtlinie (4. Fassung) gibt es **eine** Firmware, sie läuft auf dem RP2040 der Controllerfront:
- OpenKNX-Stack, ETS-Applikation Heizungsaktor (siehe `docs/konzept.md`).
- Basis über SPI: Ausgaberegister TLC5925 schreiben, mit LATCH übernehmen (mindestens alle 200 ms, sonst greift der Wächter), Summenstrom über MCP3202 (CS_ADC) lesen.
- PWM der Stellantriebe in Software (Zykluszeit Minuten, Raster 100 ms), Kanäle zeitversetzt für die Diagnose.
- Anzeige über die RGB-Kette (14 Lichtpunkte), Taster über 2 × 74HC165, 1-Wire über DS2484 (kompatibel zum OpenKNX-OneWire-Modul).
- Basiserkennung über BASE_ID (10 kΩ = Heizungsaktor).
