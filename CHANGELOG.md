# Änderungen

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
