# KNX-Firmware des HZA-12 (OpenKNX)

Erste Fassung (0.1). Sie ist gebaut und im Ablauf simuliert, aber **noch nie auf dem Gerät gelaufen** – das Muster gibt es noch nicht. Für die allererste Inbetriebnahme der Platinen ist die [`testfirmware`](../testfirmware/) gedacht.

Fertiges Paket: [`../HZA-12-Heizungsaktor-0.1.0.zip`](../HZA-12-Heizungsaktor-0.1.0.zip) – Aufbau wie bei OpenKNX-Releases, die Schritte stehen in der `Liesmich.txt` im Paket.

## Einspielen in Kürze
1. **OpenKNX-Tools** auf einem Windows-Rechner mit ETS 5 oder 6 installieren (mindestens Version 4.3.11, <https://github.com/OpenKNX/OpenKNXproducer/releases>).
2. Paket entpacken, `ETS-Applikation\Build-knxprod.ps1` mit PowerShell ausführen → `Heizungsaktor.knxprod`, in der ETS in den Katalog importieren.
3. Gerät per USB-C anschließen, `Firmware\HZA-12\USB-Upload-Firmware.ps1` ausführen (oder BOOT-Taste halten, einstecken und die `.uf2` auf das Laufwerk RPI-RP2 kopieren).
4. In der ETS physikalische Adresse und Applikation programmieren.

Die Applikation nutzt die Kennung `0xAF12` aus dem Bereich, den OpenKNX für private Entwicklungen freihält.

## Funktionen
**Je Kanal (12):**
- Ansteuerung über Stellwert 0–100 % (1 Byte, wird als PWM über die Zykluszeit ausgegeben) oder Schalten (1 Bit)
- Stellantrieb stromlos geschlossen oder stromlos offen
- Sperrobjekt mit festem Stellwert, Notwert, Verhalten nach Busspannungswiederkehr (zu, Notwert, Wert vor dem Ausfall)
- Rückmeldung Stellwert und Ventil, Störobjekt
- Prüfung, ob ein Antrieb angeschlossen ist: Steigt der Summenstrom beim Einschalten um weniger als 3 mA, meldet der Kanal eine Störung

**Gemeinsam:**
- PWM-Zykluszeit 5–60 min; die Kanäle takten gegeneinander versetzt
- Überwachung der Stellwerte (Notbetrieb, wenn der Regler nicht mehr sendet)
- Ventilschutz: alle 1–30 Tage jedes Ventil nacheinander für einige Minuten öffnen (gezählt ab dem Einschalten des Geräts)
- Sommerbetrieb (alle Ventile zu), Wärmeanforderung und höchster Stellwert, Summenstrom, Sammelstörung
- Handbetrieb an der Front mit selbsttätigem Rückfall
- Konfigurationsübertragung von OpenKNX (Kanäle kopieren, exportieren, importieren)

Noch **nicht** enthalten: eigener Temperaturregler, 1-Wire-Fühler, Logikmodul, Firmware-Update über den Bus.

### Kommunikationsobjekte
| Nr. | Objekt | Typ |
|---|---|---|
| 20 | Sommerbetrieb (Eingang) | 1 Bit |
| 21 / 22 | Wärmeanforderung / höchster Stellwert | 1 Bit / 1 Byte % |
| 23 | Summenstrom in mA | 2 Byte (9.021) |
| 24 / 25 | Sammelstörung / Störung Grundplatine | 1 Bit |
| 26 | Störungen zurücksetzen (Eingang) | 1 Bit |
| 27 / 28 | Handbetrieb aktiv / Notbetrieb aktiv | 1 Bit |
| 40 + 6·(Kanal − 1) | Stellwert (Eingang) | 1 Byte % |
| … + 1 | Schalten (Eingang) | 1 Bit |
| … + 2 | Sperren (Eingang) | 1 Bit |
| … + 3 / + 4 | Status Stellwert / Status Ventil | 1 Byte % / 1 Bit |
| … + 5 | Störung des Kanals | 1 Bit |

## Bedienung und Anzeige
| Lichtpunkt | Bedeutung |
|---|---|
| NETZ grün | Grundplatine versorgt, Ausgänge freigegeben |
| NETZ blau | wie grün, aber das Gerät ist noch nicht mit der ETS programmiert |
| NETZ rot | Grundplatine gesperrt: Netzteil ohne Spannung oder der Wächter hat abgeschaltet |
| HAND gelb | Handbetrieb |
| Kanal grün | Ventil wird geöffnet |
| Kanal schwach grün | Stellwert über 0 %, gerade Pause im Takt |
| Kanal gelb / schwach gelb | von Hand geöffnet / von Hand geschlossen |
| Kanal blau | gesperrt und geschlossen |
| Kanal rot blinkend | Störung: im Wechsel mit der Zustandsfarbe = Antrieb fehlt, rot/aus = wegen Überstrom gesperrt |

- **HAND kurz:** Handbetrieb ein/aus. Im Handbetrieb schaltet jede Kanaltaste ihr Ventil auf und zu; nicht angefasste Kanäle laufen normal weiter.
- **HAND 3 s halten:** Störungen zurücksetzen.
- **Nicht programmiertes Gerät:** Handbetrieb funktioniert bereits (alle Kanäle als stromlos geschlossen) – praktisch für den ersten Test.
- **USB-Konsole** (serielle Schnittstelle): `hza` zeigt Zustand, Strom und den gemessenen Stromanstieg je Kanal; `hza hand`, `hza 1` … `hza 12`, `hza reset`.

## Schutz
- Überstrom: Spitzenwert über 8 A schaltet sofort alle Kanäle ab, Effektivwert über 3,5 A den zuletzt eingeschalteten. Der Verursacher wird nach 1 s erneut versucht und nach dem dritten Mal gesperrt, bis die Störung zurückgesetzt wird.
- Einschalten gestaffelt (ein Kanal je halbe Sekunde) und nicht, solange mehr als 2,7 A fließen.
- Wächter: Die Impulse für die Grundplatine kommen aus einem Zeitgeber und enden, wenn die Hauptschleife 2 s lang nicht mehr läuft. Dann – und bei Busausfall – schaltet die Grundplatine alle Kanäle stromlos.

## Aufbau
| Pfad | Inhalt |
|---|---|
| `src/Heizungsaktor.xml` | Beschreibung der ETS-Applikation (Eingabe für OpenKNXproducer) |
| `src/main.cpp`, `include/hardware.h` | Start und Anschlussbelegung |
| `include/knxprod.h` | von OpenKNXproducer erzeugt – passt zur Applikation im Paket |
| `lib/OFM-Heizungsaktor/` | das Modul: Kanallogik, Treiber für Grundplatine und Front, ETS-Seiten |
| `test/sim/` | Ablauf-Simulation der Kanallogik auf dem PC |
| `scripts/` | Bibliotheken holen, Paket bauen |

## Selbst bauen
```sh
scripts/abhaengigkeiten.sh            # OpenKNX-Bibliotheken nach lib/ (Windows: scripts\Abhaengigkeiten.ps1)
python3 scripts/paket.py              # ETS-Beschreibung, Firmware und Paket unter release/
test/sim/bauen.sh && test/sim/sim     # Simulation
```
Gebraucht werden PlatformIO und OpenKNXproducer. Nach jeder Änderung an den XML-Dateien müssen Firmware **und** knxprod neu erzeugt werden; ändert sich dabei die Aufteilung der Parameter, die `ApplicationVersion` in `src/Heizungsaktor.xml` erhöhen.

## Lizenz
GPL-3.0-or-later. Verwendet OGM-Common und den KNX-Stack von OpenKNX (GPL-3.0) sowie OFM-ConfigTransfer (AGPL-3.0).
