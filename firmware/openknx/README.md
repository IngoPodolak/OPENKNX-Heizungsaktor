# KNX-Firmware des HZA-12 (OpenKNX)

Fassung 0.5 (Raumtemperaturregler, 1-Wire-Fühler, Taupunktschutz, hydraulischer Abgleich). Sie ist gebaut und im Ablauf simuliert, aber **noch nie auf dem Gerät gelaufen** – das Muster gibt es noch nicht. Für die allererste Inbetriebnahme der Platinen ist die [`testfirmware`](../testfirmware/) gedacht.

Fertiges Paket: [`../release/HZA-12-Heizungsaktor-0.5.2.zip`](../release/HZA-12-Heizungsaktor-0.5.2.zip) – Aufbau wie bei OpenKNX-Releases, die Schritte stehen in der `Liesmich.txt` im Paket.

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

**Raumtemperaturregler (bis zu 12 Räume):**
- Je Raum bis zu vier Heiz-/Kühlgeräte: Fußboden, Decke, Heizkörper, Konvektor/Gebläsekonvektor (PI-Regler mit passenden Voreinstellungen) oder Zweipunkt; jedes für Heizen, Kühlen oder beides
- Jedes Gerät wirkt auf einen Kanal dieses Aktors oder über sein Objekt „Stellwert“ auf ein anderes Gerät. Wirken mehrere Räume auf denselben Kanal (Kühlung je Stockwerk), gilt der höchste Stellwert
- Mischbetrieb: z. B. Fußbodenheizung auf Kanal 1 und Deckenkühlung auf Kanal 5 im selben Raum; ein Gerät kann als zweite Stufe mit Sollwert-Abstand arbeiten (Heizkörper hilft der Fußbodenheizung erst bei größerer Abweichung)
- Heizen/Kühlen fest, über ein Umschaltobjekt oder selbsttätig nach Temperatur
- Betriebsmodus Komfort/Standby/Nacht/Schutz (1 Byte, DPT 20.102) und Präsenzobjekt, Basis-Sollwert über Objekt
- Sollwertverschiebung als 2 Byte in K (MDT), 1 Byte Zählwert (Gira) oder 1 Bit, jeweils mit Status
- Zwei Fensterkontakte je Raum: nach einstellbarer Zeit Standby oder Frost-/Hitzeschutz
- Luftfeuchte Ist/Soll: Meldung „über Soll“, Sperre der Flächenkühlung ab einem Grenzwert
- Taupunktschutz: Taupunkt aus Ist-Temperatur und Feuchte; die Flächenkühlung wird gesperrt, bevor die gemessene Kühlfläche bzw. der Vorlauf (Objekt oder 1-Wire-Fühler) näher als der Sicherheitsabstand an den Taupunkt kommt – und auch dann, wenn ein Messwert fehlt. Ein Taupunktwächter am Kühlkreis bleibt als Notabschaltung sinnvoll
- Lüftungsstufen (1–3) für Gebläsekonvektoren, auch von Hand vorgebbar
- Boost-Ausgang (1 Bit), z. B. für einen elektrischen Handtuchheizkörper am Schaltaktor: über Objekt oder selbsttätig bei großer Abweichung, mit Höchstdauer
- Überwachung der Ist-Temperatur mit Notwert; Sollwert, Verschiebung und Betriebsmodus überstehen einen Busausfall

**1-Wire-Fühler (bis zu 16 DS18B20 am Anschluss des Aktors):**
- z. B. ein Vorlauf und zwölf Rückläufe; je Fühler Temperatur, Störung und – wenn ein Vorlauf-Fühler gewählt ist – die Spreizung zum Vorlauf
- Zuordnung über die Seriennummer (12 Zeichen). Das Objekt „Fühler suchen“ oder der Konsolenbefehl `hza wire` sendet die Nummern aller angeschlossenen Fühler als Text; Plätze ohne Nummer bekommen den nächsten freien Fühler
- Ein Fühler kann einem Raum direkt als Ist-Temperatur oder als Messwert für den Taupunktschutz dienen
- Messung alle 30 s, Suche nach neuen Fühlern alle 10 min

**Rücklauf und hydraulischer Abgleich (je Kanal ein 1-Wire-Fühler am Rücklauf, dazu ein Vorlauf-Fühler):**
- **Rücklaufbegrenzung:** Das Ventil schließt, sobald der Rücklauf den Grenzwert erreicht, und öffnet 2 K darunter wieder (Heizbetrieb).
- **Selbsttätiger Abgleich:** Die Antriebe kennen nur auf und zu, der Durchfluss lässt sich nicht drosseln – abgeglichen wird über die Zeit. Ist ein Kreis durchgewärmt (Spreizung nach 3 min Öffnung unter dem Sollwert), schließt sein Ventil für eine Pause; je kleiner die Spreizung, desto länger. Kurze Kreise nehmen den langen dann kein Wasser weg. Ohne warmen (bzw. im Kühlbetrieb kalten) Vorlauf wird nicht gesperrt.
- **Einstellhilfe für voreinstellbare Ventile (Messlauf):** Über Objekt oder `hza abgleich` bleiben alle Kreise mit Fühler für die eingestellte Dauer offen. Danach meldet jeder Kanal, auf wie viel Prozent des jetzigen Durchflusses sein Ventil gestellt werden sollte (Spreizung ÷ Soll-Spreizung; unter 100 = weiter zudrehen). Nach dem Verstellen den Messlauf wiederholen, bis alle Kreise nahe 100 % liegen.
- Das Objekt „freigegebener Anteil“ zeigt im Betrieb, wie oft der selbsttätige Abgleich eingreift – bei gut voreingestellten Ventilen bleibt es bei 100 %.
- Stellantrieb je Kanal stromlos geschlossen (NC) oder stromlos offen (NO) wählbar.

Noch **nicht** enthalten: Logikmodul, Firmware-Update über den Bus, 1-Bit-PWM-Ausgänge für fremde Schaltaktoren.

### Kommunikationsobjekte
| Nr. | Objekt | Typ |
|---|---|---|
| 20 | Sommerbetrieb (Eingang) | 1 Bit |
| 21 / 22 | Wärmeanforderung / höchster Stellwert | 1 Bit / 1 Byte % |
| 23 | Summenstrom in mA | 2 Byte (9.021) |
| 24 / 25 | Sammelstörung / Störung Grundplatine | 1 Bit |
| 26 | Störungen zurücksetzen (Eingang) | 1 Bit |
| 27 / 28 | Handbetrieb aktiv / Notbetrieb aktiv | 1 Bit |
| 29 / 30 | Abgleich-Messlauf starten / läuft | 1 Bit |
| 100 + 20·(Kanal − 1) | Stellwert (Eingang) | 1 Byte % |
| … + 1 | Schalten (Eingang) | 1 Bit |
| … + 2 | Sperren (Eingang) | 1 Bit |
| … + 3 / + 4 | Status Stellwert / Status Ventil | 1 Byte % / 1 Bit |
| … + 5 | Störung des Kanals | 1 Bit |
| … + 6 / + 7 | Abgleich: freigegebener Anteil / Messlauf: empfohlener Durchfluss | 1 Byte % |
| … + 8 | Rücklauf: Ventil vorübergehend geschlossen | 1 Bit |
| … + 9 bis + 19 | frei (Puffer) | |

Raumregler: 40 Umschaltung Heizen/Kühlen, 41 Kühlanforderung, 42 Heizanforderung der Regler. Je Raum ein Block von 50 Nummern ab 400 + 50·(Raum − 1) (Raum 1 = 400–449, Raum 12 = 950–999; Versatz 29–49 frei):

| Versatz | Objekt | Typ |
|---|---|---|
| 0 / 1 | Temperatur Ist / Luftfeuchte Ist | 2 Byte (9.001 / 9.007) |
| 2 / 3 | Temperatur Soll (Basis setzen) / Temperatur Soll aktuell | 2 Byte (9.001) |
| 4 / 5 | Luftfeuchte Soll / Luftfeuchte über Soll | 2 Byte / 1 Bit |
| 6 / 7 / 8 | Sollwertverschiebung in K / als Zählwert / wärmer-kälter | 2 Byte (9.002) / 1 Byte (6.010) / 1 Bit |
| 9 / 10 | Status Sollwertverschiebung in K / als Zählwert | 2 Byte / 1 Byte |
| 11 / 12 | Betriebsmodus / Status Betriebsmodus | 1 Byte (20.102) |
| 13 | Präsenz | 1 Bit |
| 14 / 15 | Fensterkontakt 1 / 2 (1 = offen) | 1 Bit |
| 16 / 17 / 18 | Lüftungsstufe / in Prozent / Vorgabe (0 = Automatik) | 1 Byte |
| 19 / 20 | Boost starten-beenden / Boost-Ausgang | 1 Bit |
| 21 | Störung Ist-Temperatur | 1 Bit |
| 22–25 | Stellwert Gerät A–D | 1 Byte % |
| 26 / 27 / 28 | Temperatur Kühlfläche/Vorlauf / Taupunkt / Taupunktalarm | 2 Byte / 2 Byte / 1 Bit |

1-Wire: 50 Fühler suchen, 51 gefundener Fühler (Text). Je Fühler ein Block von 10 Nummern ab 1000 + 10·(Fühler − 1) (Fühler 1 = 1000–1009, Fühler 16 = 1150–1159): Temperatur, Störung, Spreizung zum Vorlauf.

**Übersicht (ab 0.5):** 1–19 Allgemein, 20–30 Aktor zentral, 40–42 Raumregler zentral, 50–51 1-Wire zentral, 100–339 Kanäle (Ventil 1–12, je 20), 400–999 Räume 1–12 (je 50), 1000–1159 Fühler 1–16 (je 10). Die Objekte heißen nach Art, Nummer, Name und Bedeutung, z. B. „Ventil 3: Bad Stellwert“, „Raum 2: Küche Temperatur Ist“, „Fühler 5: Rücklauf Bad Temperatur“.

## Bedienung und Anzeige
| Lichtpunkt | Bedeutung |
|---|---|
| NETZ grün | Grundplatine versorgt, Ausgänge freigegeben |
| NETZ blau | wie grün, aber das Gerät ist noch nicht mit der ETS programmiert |
| NETZ rot | Grundplatine gesperrt: Netzteil ohne Spannung oder der Wächter hat abgeschaltet |
| HAND gelb | Handbetrieb |
| Kanal grün | Ventil wird geöffnet |
| Kanal türkis | Ventil wird geöffnet, Kühlbetrieb (vom Raumregler) |
| Kanal schwach grün | Stellwert über 0 %, gerade Pause im Takt |
| Kanal gelb / schwach gelb | von Hand geöffnet / von Hand geschlossen |
| Kanal blau | gesperrt und geschlossen |
| Kanal rot blinkend | Störung: im Wechsel mit der Zustandsfarbe = Antrieb fehlt, rot/aus = wegen Überstrom gesperrt |

- **HAND kurz:** Handbetrieb ein/aus. Im Handbetrieb schaltet jede Kanaltaste ihr Ventil auf und zu; nicht angefasste Kanäle laufen normal weiter.
- **HAND 3 s halten:** Störungen zurücksetzen.
- **Nicht programmiertes Gerät:** Handbetrieb funktioniert bereits (alle Kanäle als stromlos geschlossen) – praktisch für den ersten Test.
- **USB-Konsole** (serielle Schnittstelle): `hza` zeigt Zustand, Strom und den gemessenen Stromanstieg je Kanal; `hza hand`, `hza 1` … `hza 12`, `hza reset`, `hza wire`, `hza abgleich`.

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
| `test/sim/` | Ablauf-Simulation von Kanallogik und Raumreglern auf dem PC |
| `scripts/` | Bibliotheken holen, Paket bauen |

## Selbst bauen
```sh
scripts/abhaengigkeiten.sh            # OpenKNX-Bibliotheken nach lib/ (Windows: scripts\Abhaengigkeiten.ps1)
python3 scripts/paket.py              # ETS-Beschreibung, Firmware und Paket unter release/
test/sim/bauen.sh && test/sim/sim && test/sim/sim_raum && test/sim/sim_abgleich && test/sim/sim_messwandler   # Simulation
```
Gebraucht werden PlatformIO und OpenKNXproducer. Nach jeder Änderung an den XML-Dateien müssen Firmware **und** knxprod neu erzeugt werden; ändert sich dabei die Aufteilung der Parameter, die `ApplicationVersion` in `src/Heizungsaktor.xml` erhöhen.

## Lizenz
GPL-3.0-or-later. Verwendet OGM-Common und den KNX-Stack von OpenKNX (GPL-3.0) sowie OFM-ConfigTransfer (AGPL-3.0).
