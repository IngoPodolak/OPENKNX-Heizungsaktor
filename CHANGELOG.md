# Änderungen

## v1.1 – 12.12.2026
- Gehäuse nach gemeinsamer Vorgabe: Basis 22 mm, Schulter 44 mm, Front 58,8 mm (wie Dimmer); Klemmenblenden oben/unten (nur Klemmen und KNX-Stecker sichtbar, Hebel frei); runde Tastenkappen statt Federzungen.
- Neu aufgebaut nach Designrichtlinie 4. Fassung, weiterhin 6 TE mit 12 Kanälen.
- Front = gemeinsame Controllerfront: RP2040 + W25Q128 diskret, NanoBCU V2, USB-C stehend nach vorne, BOOT/RESET, 14 RGB-Lichtpunkte (12 Kanäle, NETZ, HAND), 13 Taster über 74HC165, DS2484 für 1-Wire.
- Basis ohne Controller: TLC5925 + MCP3202 am SPI hinter ISO7762, Wächter 74LVC1G123 → Ausfallzustand „alle Kanäle stromlos“.
- Anschlüsse nach Richtlinie: unten Ux Ux Nx Nx | L L N N | KNX | 1-Wire, oben 12 × A/N.
- Netzteil HLK-2M05 auf der Unterseite, Basis beidseitig bestückt.
- Ux-Optokoppler entfällt („Ux fehlt“ über Summenstrom).
- 8 mm Netz ↔ Kleinspannung, 4 mm L/N ↔ Ux, 2 mm Basis ↔ KNX als DRC-Regeln.
- Gehäuse angepasst: Servicefeld mit USB-C vorne, 14 Lichtpunkte, KNX-Klemme unten in der Schulter, Basis ohne Schraubdome.
- Generator: Ordner wie beim Schaltaktor (`leistung/`, `front/`, `fertigung/`, `gehaeuse/`), neue Hilfsskripte `route_base.sh`, `route_front.sh`, `fr_continue.sh`.

## 2026-12-12 (Designrichtlinie 4. Fassung)
- Nur noch ein Controller je Gerät: der RP2040 der Controllerfront. Die Basis hat keinen Mikrocontroller mehr.
- Front steuert die Basis über SPI durch einen ISO7762 (4 hin / 2 zurück) auf der Basis; Ausgaberegister, Messwandler und Eingangskette direkt am SPI.
- Wächter (74LVC1G123) auf der Basis: ohne Übernahme-Impulse der Front gehen die Ausgänge in den Ausfallzustand.
- X1 (2 × 7) neu belegt, Pin 14 = Kennung der Basis (BASE_ID).

## 2026-12-12 (Designrichtlinie 3. Fassung)
- Gemeinsamer Baustein `common/controllerfront/`: Frontplatine als kompletter KNX-Controller (NanoBCU V2 mit VCC2 5 V, RP2040 + 16 MB Flash, USB-C vorne, adressierbare RGB-LEDs, PROG-LED diskret, 74HC165), busversorgt; Blockschaltbild, Verbinder X1 (2 × 7), GPIO-Belegung, 10 Vorschaubilder der Frontoptik.
- Designrichtlinie 3. Fassung: USB-C in der Front unter der Magnetkappe, KNX-Klemme bleibt unten, Trennung ISO7741 auf der Basis, Basis-Controller für Echtzeitaufgaben.
- Frontoptik festgelegt: Variante 1 „Lichtpunkt“ (ein runder RGB-Lichtpunkt je Kanal) für alle Geräte.
- Offen: KiCad-Daten auf die Controllerfront umstellen.

## v1.0 – 12.12.2026
- Erster vollständiger Entwurf: Basis- und Frontplatine (KiCad), Schaltpläne, JLCPCB-Daten, Gehäuse.
- Frontplatine mit XIAO RP2040, WS2812B-2020-Anzeige und PCA9555-Tasten.
- Layout mit Freerouting, Restverbindungen mit eigenem Router; DRC ohne Fehler.
- Gehäuse schwarz mit weißer Beschriftung als eigener Druckkörper (Designrichtlinie der OpenKNX-Familie).
