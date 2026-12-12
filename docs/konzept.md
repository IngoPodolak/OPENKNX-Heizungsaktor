# ETS-Applikation (Konzept)

Die Hardware ist für eine OpenKNX-Firmware ausgelegt (RP2040, NanoBCU, 1-Wire kompatibel zum OpenKNX-OneWire-Modul). Die eigentliche Heizungsaktor-Applikation muss noch geschrieben werden. Vorschlag (orientiert an MDT):
- **Allgemein:** Ventiltyp je Kanal (stromlos zu/offen), PWM-Zykluszeit (z. B. 15 min), zyklisches Senden, Sommer/Winter, Frostschutz, Sperrobjekt, Zwangsstellung.
- **Je Kanal Eingang:** Stellgröße 1 Byte (0–100 %) **oder** Schalten 1 Bit **oder** integrierter Regler (PI) mit Soll-/Ist-Temperatur, Betriebsmodus (Komfort/Standby/Nacht/Frost), Heizen/Kühlen.
- **Notbetrieb:** Überwachung der Stellgröße – fehlt sie, feste Notstellung (z. B. 30 %).
- **Ventilspülung / Festsitzschutz:** z. B. wöchentlich alle Ventile kurz öffnen.
- **Rückmeldungen:** Ventilstatus, aktuelle Stellgröße, höchste Stellgröße aller Kanäle (für Wärmeanforderung/Pumpe).
- **Störmeldungen:** Überlast/Kurzschluss je Kanal, „Antrieb fehlt“ (Strom 0 beim Einschalten), Ux fehlt, Sammelstörung.
- **1-Wire:** bis zu ~10 Fühler, z. B. Vorlauf/Rücklauf, Spreizung als eigenes Objekt, Grenzwerte.
- **Lokale Bedienung:** Kanaltaster = Handbetrieb (an/aus/Automatik), LED-Farben je Zustand.
