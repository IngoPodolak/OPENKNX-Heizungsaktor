# Änderungen

## 2026-12-25 (Grundplatine v4.0, 8 TE – Test-Zweig `neuentwurf-8te`)
- **Neue Grundplatine 136 × 86 mm für 8 TE**, aufgebaut wie MDT und Gira: Die Elektronik wird nur aus dem Bus versorgt. Netzteil HLK-2M05, Isolator ISO7762, Messwiderstand und die Logik auf Netzpotential entfallen. Die Klemme L L N N unten rechts führt nur noch die Antriebsspannung (230 V oder 24 V AC, zum Durchbrücken).
- **Je Kanal Optotriac MOC3063 (Nullspannungsschalter) und Triac BT137S-600D.** Der TLC5925 läuft an 3,3 V und zieht je Kanal 6 mA durch die LED des Optokopplers. Wächter, Kennung (10 kΩ) und X1 bleiben, wie sie waren.
- **Klemmen WAGO 2604 im Raster 5 mm (4 kV)** für alle Netzanschlüsse: oben 3 × 2604-1108 mit eigenem N je Ausgang (24 Pole), unten 2604-1104. Damit ist der Prüfbefund zu den 2601-Klemmen (2,5 kV) erledigt.
- **Absicherung:** Feinsicherung 5 × 20 mm 2 A flink in zwei Clips (Ausschaltvermögen 1500 A, Schmelzintegral 1,9 A²s, Triac 21 A²s), Varistor 10D431K.
- **Strommessung über Stromwandler ZMCT103C** (Primärdraht von Hand), fein ×48 und grob, MCP3202 an 3,3 V. Erkennt Überlast, Kurzschluss, fehlende Antriebe und fehlende Antriebsspannung.
- **Isolierung:** 6,4 mm zwischen Netz und Schutzkleinspannung (neue Regeldatei, gemessen 6,45 mm), Frässchlitz unter jedem Optokoppler, L-Zuleitung am rechten Rand auf der Unterseite (1,6 mm FR4 als feste Isolierung).
- **Generator:** `design.py` und `pcb.py` neu für v4.0 (alle Netzleitungen fest verlegt), `route_base.sh` mit Sperrflächen während des Routens, `abstand.py` misst die neuen Abstände, `fplib.py` mit Footprints für WAGO 2604, Sicherungsclip, Optotriac mit Schlitz und Stromwandler. `fab.py` setzt Drehung und Mitte der DPAK-Triacs für JLCPCB.
- **Gehäuse 8 TE** (140 mm), Frontplatine unverändert ganz links wie beim Schaltaktor. Neue Druckdateien.
- **Firmware 0.6.2** (Applikation 0.6 unverändert): Umrechnung des Stromwandlers (fein 0,08 mA, grob 4 mA je Schritt), Grenzwerte 1,8 A effektiv und 6 A Spitze passend zur Sicherung. Simulationen angepasst und bestanden. Test-Firmware neu gebaut. 0.6.1 entfernt.
- **Alter Entwurf aufbewahrt:** Grundplatine v3.1 (6 TE) mit Vermerk in `archiv/v3.1-6TE/`.
- Dokumentation (Hardware, Sicherheit, Bestellanleitung, Lieferbarkeit, offene Punkte, Firmware-Regeln) auf v4.0 umgestellt.

## 2026-12-24 (Prüfung: Korrekturen, Test-Zweig `pruefung-korrekturen`)
- **Firmware: falsche Grundplatine sperrt alles.** Die Front misst die Kennung an X1.14 (16 Messungen je Runde, Median, Entscheidung nach 3 gleichen Runden, `common/firmware/BasisKennung.h`). Bis zur Freigabe laufen weder SPI noch Zeitgeber, LATCH bleibt low; bei falscher Kennung blinkt NETZ schnell rot und das Protokoll meldet den Fehler. Neue Simulation `test/sim/sim_kennung`. ETS-Objekte, Parameter und Speicher unverändert. Die UF2-Datei ist noch nicht neu übersetzt.
- **Warnhinweise** in `README.md`, `docs/sicherheit.md` und `docs/offene-punkte.md`: Die 24-V-Ventilklemmen immer wie 230 V behandeln, das Netzteil HLK-2M05 trennt nur mit 3 kV (keine Schutzkleinspannung); das erste Muster nur mit 24 V aus einem Trenntransformator betreiben.
- **Anleitung NanoBCU:** gerade Stiftleiste, etwa 6 mm Abstand, Stifte bündig kürzen (vorher stand „gewinkelt“).
- `common/` aktualisiert (Stapelabstand je Gerät, Isolierhaube im Gehäusewerkzeug, gemeinsame Kennungsprüfung); das Gehäuse des Heizungsaktors ändert sich dadurch nicht.

## 2026-12-23 (Universal-Front v1.1: USB-C bündig)
- **USB-C-Buchse 10,5 mm hoch** (G-Switch GT-USB-7051A, C2843970) statt 8,8 mm: Die alte lag 2,8 mm tief, Kabel mit dickem Steckergehäuse kamen nicht ganz hinein. Jetzt endet die Buchse am Boden einer 1,2 mm tiefen Mulde in der Frontkappe (13,0 × 7,2 mm, größer als jedes genormte Steckergehäuse). Die Frontplatine gilt weiter für alle drei Geräte; die 8,8-mm-Buchse passt nicht mehr darauf.
- **Neue Bestelldateien** für die Frontplatine (Gerber und Stückliste). Schaltung und Firmware unverändert.
- **Gehäuse:** Frontkappe neu (`druck/HZA-12_kappe.3mf`), weiter ohne Stützen druckbar.

## 2026-12-23 (Gehäuse: zwei Riegel)
- **Hutschiene:** zwei Riegel, gleich weit von der Mitte (vorher einer außermittig; in der Mitte sitzt das Netzteil). Neu zu drucken: `druck/HZA-12_unterteil.3mf` und `druck/HZA-12_riegel.3mf`. Platine und Firmware unverändert.

## 2026-12-23 (Grundplatine v3.1, Netzteil passte nicht ins Gehäuse)
- **Das Netzteil HLK-2M05 stieß gegen die Hutschiene** (6,6 mm zu tief). Es liegt jetzt quer neben der Schiene, zwischen der Trennstufe U5 und der Klemme „NETZ“. „NETZ“ bleibt vierpolig (L L N N) und sitzt weiter rechts, direkt neben „ANTRIEBE“. RV2, F2 und der Frässchlitz sind mitgewandert, Abstände zu L/N weiter mindestens 6 mm.
- **Klemme „ANTRIEBE“: Reihenfolge jetzt L L N N** (vorher N N L L), also gleich wie „NETZ“.
- **Löcher vergrößert:** Varistoren (0,6 → 1,0 mm und 0,8 → 1,1 mm; die Drähte sind selbst 0,6 bzw. 0,8 mm dick) und Netzteil (1,0 → 1,2 mm).
- **Gehäuse, Unterteil:** Die Auflageleiste ist dort ausgespart, wo Lötstellen oder Bauteile unter der Platine liegen; vorher hätte die Platine auf Lötstellen aufgelegen. Nur `druck/HZA-12_unterteil.3mf` neu (dazu `HZA-12_blende_unten.3mf` wegen der verschobenen Klemmen); der Riegel sitzt weiter rechts.
- **Neue Bestelldateien** (Gerber und CPL). Stückliste und Firmware unverändert.

## 2026-12-23 (Lötreihenfolge)
- Fertigungshinweis: Die Pins des Varistors RV2 liegen unter dem Netzteil. RV2 zuerst einlöten und bündig kürzen, erst dann das Netzteil.
- Neues Prüfwerkzeug `common/werkzeuge/kollision.py`. Platine, Bestelldateien und Firmware unverändert.

## 2026-12-22 (Firmware 0.6.1, Probelauf der fertigen Firmware)
- **KNX-Stack: Endlosschleife behoben.** Sendete ein Objekt ohne Gruppenadresse, dessen Nummer kleiner ist als die des ersten verknüpften Objekts, blieb das Gerät hängen und startete alle 16 s neu. Der Fehler steckt in den veröffentlichten Ständen von OpenKNX/knx und ist dort erst in einem Entwicklungszweig behoben (`knx.patch`). Solche Objekte senden außerdem nicht mehr an 0/0/0.
- Geprüft mit der fertigen uf2 in einem RP2040-Emulator an einer Grundplatine nach der Netzliste der Platine: Start, KNX-Anmeldung, PROG-Taste, Programmierung über den Bus, Stellwerte, Ausgänge, Strommessung, Fronttasten. Nicht am Gerät erprobt.
- ETS-Applikation und Platinen unverändert.

## 2026-12-22 (Prüfung vor der Bestellung)
- **Front, USB-C-Buchse:** Das Langloch 0,72 × 0,52 mm für den Führungszapfen lag unter der Fertigungsgrenze von JLCPCB (nicht metallisierte Langlöcher ab 1,0 mm). Jetzt zwei runde Löcher 0,6 und 0,75 mm; Leiterbahnen unverändert.
- Unterlagen: Gate-Widerstand 120 Ω, Bestückung der Front berichtigt. Grundplatine und Firmware unverändert.

## 2026-12-22 (Netzeingang der Grundplatine, zweite Prüfung)
- **Abstand L–N am Netzeingang:** L und N lagen an vier Stellen nur 0,8 mm auseinander, teils vor der Sicherung F2. Bahnen neu verlegt, Anschlüsse des Varistors RV2 getauscht: jetzt mindestens 2,1 mm (zwischen den Klemmenstiften bauartbedingt 1,6 mm). Bahnen vor der Sicherung 0,8 statt 0,5 mm breit.
- Neue Regel L–N in der Prüfdatei und in `gen/abstand.py`; vorher wurde dieser Abstand nicht geprüft.
- Bauteile, Bestückungsliste und Firmware unverändert.

## 2026-12-22 (Bauteile, Bestückung, Gehäuse)
- **Triac BT137S-600E** statt 600D (nur 46 Stück lagernd): störfester, braucht 10 mA Zündstrom. Treiberstrom deshalb 19 mA (R1 = 1 kΩ), Gate-Widerstände 120 Ω.
- Isolator CA-IS3762LW, Wächter SN74LVC1G123DCTR (C123302), Messwiderstand C160588 – alle lagernd.
- **1-Wire:** R6 4,7 Ω statt 47 Ω; bei 13 gleichzeitig messenden Fühlern wäre die Versorgung unter 3,0 V gefallen.
- **Bestückungsliste:** U4, U7, U8 und der Elko C3 waren verdreht, die Triacs um 1,9 mm versetzt eingetragen; berichtigt.
- Leiterbild der Grundplatine und Firmware unverändert.
- **Gehäuse (gemeinsamer Generator):**
  - Die Rastarme der Frontkappe hingen lose im Modell und wären beim Druck abgefallen; jetzt fest mit der Kappe verbunden und so versetzt, dass sie neben der Buchse X1 Federweg haben.
  - Die Frontplatine wird in der Kappe gehalten (vorher nur von X1; am rechten Rand hätte sie bei Tastendruck nachgegeben).
  - Rundum 0,35 mm Luft für die Basisplatine (vorher 0). Tasten 0,5 mm länger, passend zu den 1,5 mm hohen Tastern.
  - Lichtpunkte als geschlossene weiße Fenster mit Lichtschacht statt offener Löcher, neues Fenster für die PROG-LED, größere USB-C-Öffnung.
  - Tasten mit der Sichtseite aufs Bett, Auflageleisten angeschrägt, Lüftungsschlitze unten und oben, Schrift durchgehend fett.
- **Gemeinsame Controllerfront:** Lichtpunkte WS2812B-2020-V6 (C52917434) statt des nicht mehr lagernden Typs. Leiterbild unverändert, Front in allen drei Repositories identisch.
- **Neues Werkzeug `common/werkzeuge/cpl_pruefen.py`:** gleicht Drehung und Lage aller Teile mit der Bauteil-Bibliothek von JLCPCB ab und meldet Teile, die nicht auf ihr Lötbild passen.

## 2026-12-14 (Gehäuse, KNX-Klemme gedreht)
- Druckdateien als 3MF in `gehaeuse/druck/` (je Teil eine Datei, Schrift und Akzente als Teile im selben Objekt, Farben vorbelegt) statt einzelner STL; neues Werkzeug `common/werkzeuge/druck3mf.py`.
- „KNX“ in der Reihe der Gruppentitel, „HAND“ über der Leuchte in der Flucht von „NETZ“.
- Gehäuse: KNX-Öffnung innen über die ganze Breite offen (statt Schlitz) und auf derselben Linie wie die übrigen Klemmen; „KNX“ steht auf der Höhe der anderen Klemmenbeschriftungen.
- Klemme der Ventilspannung heißt am Gehäuse „ANTRIEBE“ mit N N L L (statt „Ux / Nx“ mit N N U U).
- Gehäuse überarbeitet: KNX-Öffnung reicht durch die Außenwand (Leitungen von außen, Stecker samt Leitungen nach vorne abziehbar); Hebelklemmen und Sicherungen enden auf einer Linie, der Streifen zur Frontkappe ist gleich breit; RESET, PROG, USB und BOOT linksbündig in einer Spalte.
- **Gehäuse neu (gemeinsam für alle Geräte):** `common/werkzeuge/gehaeuse.py` erzeugt aus den KiCad-Platinen und `gehaeuse/gehaeuse.json` das Hutschienengehäuse – Unterteil, Klemmenblenden oben/unten, Frontkappe als Wanne, Tasten, Riegel. Schwarz mit weißer Schrift (0,6 mm eingelegt), Kürzel, PROG, RESET und KNX rot. Platine überall abgedeckt, offen nur über den Hebeln der Klemmen und dem KNX-Stecker; Riegel ohne Werkzeug lösbar. Druck ohne Stützen, Druckdateien in `gehaeuse/druck/`, Ansichten in `gehaeuse/bilder/`, Beschreibung in `gehaeuse/README.md`.
- **KNX-Klemme um 90° gedreht:** Pole jetzt nebeneinander wie beim Original-Stecker (rot + rechts, schwarz − links, Leitung von unten). Fertigungsdaten und Platinenbilder neu, DRC ohne neue elektrische Fehler; die Bestückungsumrisse der KNX-Klemme berühren die von U5 und der 1-Wire-Klemme (siehe `docs/offene-punkte.md`).
- Designrichtlinie, Abschnitt 3.1 (Gehäuse), auf den neuen Stand gebracht.
- Für die gedrehte KNX-Klemme ist die 1-Wire-Klemme 1,2 mm nach links gerückt und die KNX-Insel neu verdrahtet (Freerouting, Rest mit `fixup.py`). `gen/autoroute.py` kennt die Netzklasse UX, `gen/ses_import.py` übernimmt gesperrte Bahnen nicht doppelt.
- Bisheriges Gehäuse (`gen/housing.py`, `gehaeuse/HZA12_*`, `docs/bilder/gehaeuse/`) entfernt; `gen/build.sh` ruft den gemeinsamen Generator.

## 2026-12-14 (Firmware/ETS-Applikation 0.6: Raumregelung mit OpenKNX ClimateControl)
- **Raumtemperaturregelung** kommt jetzt aus dem OpenKNX-Modul **OFM-ClimateControl** (12 Räume, je 2 Heiz-/Kühlsysteme, PI/Zweipunkt, Betriebsmodi, Fenster offen, Sommer/Winter) statt aus einem eigenen Regler. Je Kanal unter „Ansteuerung“ Raum und System wählen; der Kanal folgt intern dem Ausgang „Pulsweitenmodulation“.
- Eigener Raumregler entfernt (`HeizungsaktorRaum.*`, `scripts/raumxml.py`, Simulation `test_raum`). Damit entfallen Taupunktschutz, Lüftungsstufen, Boost, Luftfeuchte-Sperre und vier Geräte je Raum.
- 1-Wire-Seiten erzeugt jetzt `scripts/wirexml.py`; `scripts/klima_einbinden.py` passt ClimateControl an (Objektblock 50 je Raum, Objektnamen „Raum 3: Bad …“). `abhaengigkeiten.sh`/`.ps1` holen OFM-ClimateControl (Stand `0b1b82a`).
- Objekte: Klimasteuerung zentral 40–43, Raum n ab 400 + 50·(n − 1); übrige Nummern unverändert.
- Paket `firmware/release/HZA-12-Heizungsaktor-0.6.0.zip` und `.uf2` (ersetzt 0.5.2). Simulation bestanden. Nicht am Gerät erprobt.

## 2026-12-14 (Repository aufgeräumt)
- **README neu** im gemeinsamen Aufbau der Familie: Beschreibung, Eckdaten, Bilder, Dokumentation, Firmware und ETS-Applikation, Projektstand, Aufbau, Gerätefamilie.
- **Einheitliche Ablage:** Release-Paket und Firmware unter `firmware/release/` (`HZA-12-Heizungsaktor-0.5.2.zip` und `.uf2`); `scripts/paket.py` legt sie dort ab. Benennung wie bei den anderen Geräten (Produkt „Heizungsaktor HZA-12“, Applikation „HZA-12-Heizungsaktor“).
- **Bilder:** Platinenansichten Basis oben/unten und Controllerfront aus den KiCad-Daten (`common/werkzeuge/platinenbild.py`).
- Gehäusebeschreibung nach `gehaeuse/README.md` (wie in den anderen Repositories), Designrichtlinie nur noch in `common/designrichtlinie.md`, Lizenzdatei einheitlich.

## 2026-12-14 (Firmware/ETS-Applikation 0.5: Objekte geordnet)
- **Objektnummern neu geordnet** mit festen Blöcken und Puffer: Aktor zentral 20–30, Raumregler zentral 40–42, 1-Wire zentral 50–51, Ventil n ab 100 + 20·(n − 1), Raum n ab 400 + 50·(n − 1), Fühler n ab 1000 + 10·(n − 1). Tabelle in `firmware/openknx/README.md`. Blockgröße über ein unsichtbares Reserve-Objekt am Blockende.
- **Objektnamen** nach Art, Nummer, Name und Bedeutung: „Ventil 3: Bad Stellwert“, „Raum 2: Küche Temperatur Ist“, „Fühler 5: Rücklauf Bad Temperatur“; Spalte Funktion entsprechend.
- Paket `firmware/HZA-12-Heizungsaktor-0.5.2.zip` (ersetzt 0.4.2). Simulation unverändert bestanden. Nicht am Gerät erprobt.

## 2026-12-14 (Stapelabstand 24 mm)
- **Stapelabstand Basis → Controllerfront von 22 auf 24 mm** (gemeinsame Festlegung für alle drei Geräte, Anlass ist der Schaltaktor: KNX-Modul der Universal-Front über einem Relais). Frontfläche 60,8 statt 58,8 mm; Basis und Schulter unverändert.
- Gehäuse: `gen/housing.py` mit Parameter `STACK`, OpenSCAD-Quelle neu erzeugt, STL von Oberteil, Unterteil, Kappe, Kappenschrift und Tasten neu gerechnet. Das Vorschaubild ist noch das alte (2 mm niedriger).
- Stiftleiste X1: Stiftenden 19–22 mm über der Platine (vorher 17–20); Bestellanleitung, Handbestückungsliste und Doku angepasst. Die Platinen ändern sich nicht.

## 2026-12-14 (gemeinsame Front: Drehwinkel je Bauteil, Dimmer-Abschnitt)
Mit dem Dimmer- und dem Schaltaktor-Repository abgeglichen, `common/controllerfront/` ist in allen drei gleich:
- **Bestückungsliste der Front:** Die Korrektur der Drehwinkel richtet sich jetzt nach der LCSC-Nummer statt nach der Bauform (`kicad/gen/fab.py`). Gegenüber der Tabelle je Bauform ändern sich RP2040 (keine Korrektur), die 14 Lichtpunkte (keine Korrektur) und U6 (180° statt −90°); Grund: Vergleich von Pad 1 mit den Lötbildern der JLC-Bibliothek. Die Spiegelung der Rückseite bleibt. An einer echten Bestellung nicht bestätigt, in der JLCPCB-Vorschau prüfen.
- **Front-Platine:** VBUS-Leiterbahnen verbreitert, wo Platz ist. DRC 0 offen, 0 Abstandsfehler.
- **Beschreibung:** Abschnitt 6a mit den Abweichungen des LED-Dimmers (Basis mit eigenem Controller, LATCH = Reset).

## Offene Punkte geklärt, Firmware 0.4.2 – 14.12.2026
- **Messwandler-Prüfung am PC nachgewiesen:** Die Bewertung liegt jetzt in `HzaAdcGuard.h` und hat eine eigene Simulation (`sim_messwandler`): Netzausfall wird nach 6 ms erkannt, kein falscher Kurzschluss bei Netzausfall und Netzwiederkehr, Front ohne Basis, echter Überstrom löst weiter aus. Ablauf der Firmware unverändert.
- **NanoBCU:** Lötbild der Front mit der OpenKNX-KiCad-Bibliothek verglichen (unverändert `NanoBCU_Soldered`, Namen auf der Rückseite aufgedruckt). Einbaulage in Bestellanleitung und offenen Punkten beschrieben.
- **Front, Bestückungsdatei:** Drehwinkel für JLCPCB umgerechnet (Korrektur je Bauform, Unterseite gespiegelt); bisher standen die KiCad-Winkel unverändert darin. Gerber-Daten unverändert.
- **Gemeinsame Front-Beschreibung:** Absatz zum Schaltaktor (X1.10) übernommen, lange Stiftleiste und Einbau der NanoBCU ergänzt – gleichlautend in allen drei Repositories.
- Bestellanleitung und `docs/offene-punkte.md` auf Grundplatine v3.0 und Universal-Front umgeschrieben.

## 2026-12-14 (gemeinsame Front-Beschreibung)
- `common/controllerfront/README.md` aus dem Schaltaktor-Repository übernommen: Hinweis zum abweichenden Ablauf beim Schaltaktor (X1.10 high-aktiv, keine LATCH-Flanke vor dem Schieben) und berichtigte Lage von X1 an dessen Basis. Für dieses Gerät ändert sich nichts.

## Prüfung Grundplatine v3.0 mit Universal-Front, Firmware 0.4.1 – 14.12.2026
- Geprüft: Belegung und Lage von X1 (Front ↔ Basis deckungsgleich, Pin 1 auf Pin 1), Netze aller Bausteine der Front, LED- und Tasterkette, Polung von Dioden, Elko, Netzteil und Isolator, Abstände, DRC beider Platinen (keine Abstandsfehler, keine offenen Verbindungen).
- **Firmware 0.4.1:** Mit dem ISO7762F meldet die Rückmeldung der Basis auch dann „freigegeben“, wenn die Basis keine 230 V hat. Die Firmware prüft jetzt zusätzlich, ob der Messwandler antwortet; sonst wäre „Störung Grundplatine“ nie gekommen, und bei Netzausfall mit eingeschalteten Kanälen hätte der Kurzschlussschutz falsch ausgelöst. Der Nullpunkt wird nur noch aus glaubhaften Werten nachgeführt.
- **Test-Firmware:** Rückmeldung der Basis auf GPIO 22 (war noch 14 – NETZ hätte mit der Universal-Front dauernd rot gezeigt), gleiche Prüfung des Messwandlers, neu gebaut.
- **X1:** Die Basis braucht eine Stiftleiste mit langen Stiften (Stiftende 17–20 mm über der Platine); bei 22 mm Stapelabstand und 8,5 mm hoher Buchse reicht eine gewöhnliche Stiftleiste nicht. In Bestellanleitung, Handbestückungsliste und Doku eingetragen.
- `gen/abgleich.py` prüft nur noch die Grundplatine (die Front hat ihren eigenen Generator).

## Grundplatine v3.0 – 14.12.2026
- **X1 direkt gesteckt:** Die Grundplatine passt jetzt zur Universal-Controllerfront. X1 sitzt am linken Rand genau unter der Front (Pin 1 bei x 2,83 / y 47,1 mm); das 14-polige Flachbandkabel entfällt.
- KNX-Insel nach links: 1-Wire, KNX-Klemme und Isolator unten links, X1 im Streifen darüber; 8 mm zu allem anderen (nachgemessen mit `gen/abstand.py`), Frässchlitz unter dem Isolator verlängert.
- Ux/Nx-Eingang mit Sicherung F1, Varistor RV1, Messwiderstand R3 und Differenzverstärkern nach rechts; Nx-Zuleitung am rechten Rand. Klemmen unten von links: 1-Wire, KNX, L L N N, Nx Nx Ux Ux.
- Netzteil HLK-2M05 stehend (Netzseite unten, Ausgang oben, Frässchlitz dazwischen); Wächter neben den Isolator.
- Isolator **ISO7762FDWR** (C5216457, Ersatz CA-IS3762LW) statt ISO7762DWR – einheitlich nach Designrichtlinie.
- IRQ der Front auf **GPIO 22** (Firmware angepasst).
- Eigene HZA-Frontplatine (`front/`, `fertigung/HZA12_Front`) entfernt – es gilt `common/controllerfront/kicad`.
- Gehäuse v1.2: Klemmenfenster, Beschriftung und Front (101 × 36 mm, TS-1187A-Taster) angepasst, STL neu erzeugt.
- DRC ohne Fehler und ohne offene Verbindungen.

## Firmware 0.4 – 13.12.2026
- **Rücklaufbegrenzung** je Kanal und **selbsttätiger hydraulischer Abgleich** über die Spreizung (zeitweises Schließen durchgewärmter Kreise).
- **Messlauf als Einstellhilfe** für voreinstellbare Ventile: empfohlener Durchfluss je Kreis in Prozent des jetzigen.
- Applikationsversion 0.4; die Objektnummern von Räumen und 1-Wire-Fühlern haben sich erneut verschoben.

## Firmware 0.3 – 13.12.2026
- **1-Wire-Fühler:** bis zu 16 DS18B20 (z. B. ein Vorlauf, zwölf Rückläufe) mit Temperatur, Störung und Spreizung zum Vorlauf; Zuordnung über die Seriennummer.
- **Taupunktschutz** je Raum: Taupunkt aus Temperatur und Feuchte, Sperre der Flächenkühlung mit Sicherheitsabstand; Messwert der Kühlfläche/des Vorlaufs über Objekt oder 1-Wire-Fühler.
- Räume können ihre Ist-Temperatur direkt von einem 1-Wire-Fühler nehmen.
- Applikationsversion 0.3 (die Objektnummern der Räume haben sich gegenüber 0.2 verschoben).

## Firmware 0.2 – 12.12.2026
- **Raumtemperaturregler** für bis zu 12 Räume: je Raum bis zu vier Heiz-/Kühlgeräte (Fußboden, Decke, Heizkörper, Konvektor), Mischbetrieb und gemeinsame Kanäle, Betriebsmodus, Sollwertverschiebung (MDT- und Gira-Art), Fensterkontakte, Luftfeuchte, Lüftungsstufen, Boost-Ausgang.
- Applikationsversion 0.2: Firmware und knxprod gehören zusammen; die knxprod neu erzeugen und das Gerät neu programmieren.

## v2.1 – 12.12.2026 (Grundplatine)
- **Messwandler U6 im SOIC-8** (MCP3202-CI/SN, C56997) statt MSOP-8: Die MSOP-Ausführung war bei JLCPCB nicht lieferbar. Schaltung und Firmware unverändert; Grundplatine neu verlegt und geprüft. Frontplatine unverändert.

## Firmware 0.1 – 12.12.2026
- **KNX-Firmware auf Basis von OpenKNX** (`firmware/openknx/`) mit ETS-Applikation: je Kanal Stellwert (PWM) oder Schalten, Ventilart, Sperre, Notwert, Rückmeldungen, Antriebserkennung über den Summenstrom; dazu Ventilschutz, Sommerbetrieb, Wärmeanforderung, Überstromschutz und Handbetrieb an der Front.
- Release-Paket im OpenKNX-Format (`firmware/HZA-12-Heizungsaktor-0.2.0.zip`).
- Stückliste: Nummern für alle Teile; Sicherung F2 als 2410 für 250 V AC beschrieben (das frühere Beispiel passte nicht auf den Platz).

## v2.0 – 12.12.2026 (Triac-Ausgänge)
Frontplatine und Gehäuse unverändert. Die MOSFET-Fassung bleibt im Branch `v1.2-mosfet` erhalten.
- **Ausgänge mit Triacs** (BT137S-600D, DPAK) statt Gleichrichter + MOSFET + Photovoltaik-Treiber + Selbsthaltung – wie bei gekauften Heizungsaktoren. 86 statt 154 Bauteile auf der Grundplatine.
- **Nur noch Wechselspannung** an Ux (24 V AC oder 230 V AC).
- **Logik der Basis auf Ux-Potential:** Der TLC5925 zieht den Zündstrom direkt aus den Gates, Optokoppler je Kanal entfallen. Verstärkt getrennt sind die KNX-Insel (8,0 mm, ISO7762) und der Netzteil-Eingang.
- **Strommessung** mit Messwiderstand 50 mΩ und zwei Verstärkerbereichen (1,2 mA und 4,9 mA Auflösung) statt ACS724 (11 mA) – einzelne 230-V-Antriebe sind damit erkennbar.
- **Sicherung F1 flink** (TR5 370, 4 A) und auf die Triacs abgestimmt; Kurzschlussschutz über Sicherung und Firmware statt je Kanal.
- **Einseitige SMD-Bestückung:** Messwandler, Wächter und 1-Wire-Schutz sind nach oben gewandert; unten sitzt nur noch das Netzteil.
- ISO7762-Footprint mit gekürzten Pads (8,0 mm zwischen den Padreihen statt 7,25 mm).
- Grundplatine vollständig aus dem Generator erzeugbar (`pcb.py base`, `route_base.sh`).

## v1.2 – 12.12.2026 (Durchsicht der Grundplatine vor dem ersten Muster)
Frontplatine und Gehäuse unverändert.
- **ISO7762 richtig angeschlossen** (Pinbelegung nach TI-Datenblatt; vorher Masse und Kanäle vertauscht). Rückkanal IRQ meldet jetzt den Zustand von /OE (Ausgänge freigegeben / Wächter oder Netzteil aus).
- **Wächter 74LVC1G123DCT:** richtiger Footprint (SSOP-8 2,95 × 2,8 mm statt SOT-23-8), neu platziert, GND angeschlossen; Trigger an der fallenden Flanke von LATCH.
- **Laststrompfade fest und breit verlegt:** Ux/Nx-Zuleitung 1,0–1,6 mm mit vier Durchkontaktierungen, Stromsensor ohne Lagenwechsel, je Kanal 0,6–0,7 mm. Vorher lief ein Kanal über eine 0,18 mm breite Umleitung.
- **Abstände:** Sperrstreifen zwischen den Kanälen (mindestens 0,85 mm statt stellenweise 0,26 mm), Ux-Zuleitung ↔ Nx vor der Sicherung 2,5 mm (Engstelle 1,5 mm) statt 0,85 mm, Regel L/N ↔ Ux von 4 auf 6 mm.
- **KNX-Insel von Hand verlegt:** alle sechs Isolator-Leitungen zu X1 angeschlossen (LATCH und IRQ fehlten), 1-Wire-Schutz (U4, R6) auf die Unterseite unter die 1-Wire-Klemme.
- **Versorgung:** Ferritperle L1 statt Schottky-Diode D1 hinter dem Netzteil (volle 5 V für ACS724 und TLP3910).
- **Shunt 0,22 Ω** statt 0,47 Ω: Abschaltung bei ca. 2,7 A statt 1,3 A (mehrere Antriebe je Kanal).
- Steuerleitungen aller Kanäle sind Kopien von Kanal 1 bzw. 2.
- Neue Prüfskripte `gen/abstand.py` (unabhängige Abstandsmessung), `gen/abgleich.py` (Platine gegen `design.py`), `gen/kanalkopie.py`.
- Doku: Belastbarkeit, Erstinbetriebnahme Schritt für Schritt, Firmware-Regeln für die Basis.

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
