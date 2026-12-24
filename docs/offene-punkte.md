# Offene Punkte (Grundplatine v4.0, 8 TE, Universal-Front unverändert)

Stand 25.12.2026. Die Punkte zur früheren Grundplatine v3.1 (6 TE) stehen im [Archiv](../archiv/v3.1-6TE/docs/offene-punkte.md).

## Vor der Bestellung prüfen
1. **Busstrom:** Die LEDs der Optokoppler ziehen 6 mA je eingeschaltetem Kanal aus den 5 V der NanoBCU, bei 12 Kanälen 72 mA zusätzlich. Am Datenblatt der NanoBCU V2 (NCN5130, VDD2) prüfen, ob das zusammen mit Front und Lichtpunkten reicht; die Busstromaufnahme des Geräts danach messen. Ausweg: R1 auf 3,6 kΩ (5 mA, gerade noch der garantierte Zündstrom des MOC3063) oder die Firmware schaltet nicht mehr als z. B. 8 Kanäle gleichzeitig ein (PWM versetzt).
2. **Stromwandler ZMCT103C:** Lage des Lochs und der Stifte mit dem echten Teil vergleichen. Angenommen ist ein Körper 18,2 × 10,2 mm mit den Sekundärstiften bei ±5,9 mm (Lötbild aus der JLCPCB-Bibliothek) und dem Loch in Richtung der 10,2-mm-Seite. Liegt das Loch anders, müssen die Lötaugen für den Primärdraht wandern (`gen/fplib.py`, `zmct103c()`).
3. **WAGO 2604-1108:** nur 66 Stück bei JLCPCB auf Lager (3 je Gerät). Ersatz: je Gerät 6 × 2604-1104 (C3309598) passen nicht (zu breit); 4 × 2604-1106 (C3818565) bräuchten einen anderen Footprint. Vor der Bestellung Lagerbestand ansehen.
4. **Triac BT137S-600D-GK (C18186226):** Lötflächen und Drehung sind am gleichen Gehäuse (C256458) nachgerechnet, weil die Bibliothek für dieses Teil keine Daten hat. In der JLC-Vorschau prüfen (Kühlfahne oben).
5. **Abstand Triac ↔ Klemme:** Die Kühlfahne der Triacs endet 0,7 mm vor dem Gehäuse der Klemmen oben. Mit den echten Teilen prüfen.
6. **Gate-Widerstand zwischen den Beinen:** Der 1-kΩ-Widerstand jedes Kanals sitzt zwischen den Beinen des Triacs (außerhalb des Kunststoffkörpers). `kollision.py` meldet das, weil der Umriss des Triacs die Beine einschließt. In der JLC-Vorschau ansehen.
7. **Sicherung im Gehäuse:** F1 sitzt unten auf der Grundplatine unter der Abdeckung, nicht von außen erreichbar. Tausch nur bei geöffnetem Gehäuse (spannungsfrei).
8. **Gehäuse 8 TE:** neu erzeugt (Front 6 TE ganz links). Riegel an der Hutschiene in der Mitte, Platz für den Stromwandler (19,2 mm hoch) und den Varistor unter der Frontkappe am Muster prüfen.

## Firmware (nächste Schritte)
1. **Durchgeschlagener Triac:** Alarm, wenn Strom fließt, obwohl alle Kanäle aus sind (z. B. über 3 mA länger als 2 s). Noch nicht umgesetzt.
2. **Regelmäßiger Antriebstest:** z. B. einmal am Tag jeden Kanal kurz zuschalten und den Stromanstieg prüfen; bei stromlos offenen Antrieben nur kurz, damit sich das Ventil nicht bewegt. Die Erkennung beim Einschalten gibt es schon („Antrieb fehlt“ unter 3 mA).
3. **Ventil öffnet nicht:** über den Rücklauffühler des Kreises – Temperatur steigt nach dem Öffnen nicht. Noch nicht umgesetzt.
4. Firmware 0.6.2 passt nur zur Grundplatine v4.0 (Messbereich des Stromwandlers). Auf einer v3.1 würde sie den Strom falsch umrechnen.

## Erstinbetriebnahme (Reihenfolge)
Erst `sicherheit.md` lesen.
1. Front allein am KNX-Bus: 3,3 V, USB, Programmierung, Lichtpunkte, Taster.
2. Basis stecken, **ohne Antriebsspannung**: Test-Firmware zeigt „frei“ und den Nullpunkt des Wandlers um 2048. Jeden Kanal schalten: die LED des Optokopplers zieht 6 mA (Busstrom bzw. Strom an X1.5 messen).
3. **24 V AC aus einem Sicherheitstransformator** an L L N N, je Kanal einen 24-V-Antrieb oder eine kleine Glühlampe: jeden Kanal schalten, Summenstrom in beiden Bereichen lesen.
4. Wächter: Firmware anhalten bzw. Front abziehen → alle Kanäle fallen nach ca. 0,5 s ab, IRQ geht auf high.
5. Überstrom bei 24 V AC: Last über 1,8 A an einem Kanal → Firmware muss abschalten.
6. Erst danach 230 V, zuerst mit einem Antrieb. Prüfen, dass ein einzelner 230-V-Antrieb (wenige mA) sauber ein- und ausschaltet.

## Stand der Prüfung (25.12.2026)
- KiCad-Regelprüfung der Grundplatine: keine Abstandsfehler, alle Netze verbunden (übrig: Hinweise zu Bibliotheken, Bestückungsdruck und Bauteilumrissen).
- `gen/abgleich.py`: jedes Pad stimmt mit `design.py` überein. `gen/abstand.py`: Netz ↔ Schutzkleinspannung 6,45 mm, L ↔ N 2,10 mm, Ventile untereinander 1,62 mm, Ventil ↔ N 2,10 mm, Ventil ↔ Gate 1,55 mm.
- Bestückungsliste gegen die JLCPCB-Bibliothek geprüft (`cpl_pruefen.py`): alle Teile passen, Triacs von Hand nachgerechnet.
- Firmware 0.6.2 gebaut (RAM 22 %, Flash 35 %), alle Simulationen bestanden (`firmware/openknx/test/sim`). Test-Firmware gebaut.
- Nicht geprüft, weil kein Muster existiert: Erwärmung, Störfestigkeit (Burst/Surge), Zünden des MOC3063 bei 24 V AC, Verhalten bei sehr kleinen Lastströmen (230-V-Antriebe).

## Bekannte Kleinigkeiten
- Bestückungsdruck überlappt an einigen Stellen Pads oder andere Beschriftung (wird beim Belichten abgeschnitten).
- Mit angestecktem USB ist der KNX-Bus mit dem PC verbunden (wie bei allen OpenKNX-Geräten) – USB nur zum Einrichten.
