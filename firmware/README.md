# Firmware

Folgt. Geplant nach Designrichtlinie (3. Fassung):
- **Front (Controllerfront):** OpenKNX-Stack auf dem RP2040 der gemeinsamen Controllerfront – ETS-Applikation Heizungsaktor (siehe `docs/konzept.md`), Anzeige über die RGB-Kette, Taster über 74HC165.
- **Basis:** Basis-Controller (RP2040) – PWM der 12 Kanäle, Strommessung, Diagnose (Überlast, Antrieb fehlt, Ux fehlt), LINK-Protokoll zur Front.
