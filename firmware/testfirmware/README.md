# Test-Firmware HZA-12 (Inbetriebnahme)

Für das erste Muster, **ohne KNX**: Die Kanaltaster schalten die Ausgänge, die Lichtpunkte zeigen den Zustand, der Summenstrom wird gemessen und über USB ausgegeben. Der Wächter der Basis wird laufend bedient. Passend zur Grundplatine v3.0 (Triac) mit der Universal-Controllerfront (Rückmeldung der Basis an GPIO 22).

> Stand: übersetzt ohne Fehler, aber **noch nie auf echter Hardware gelaufen** – es gibt noch kein Muster. Fehler bei der ersten Inbetriebnahme sind möglich.

## Aufspielen
1. Front über USB-C mit dem PC verbinden (die Front läuft dann aus USB, KNX muss nicht angeschlossen sein).
2. **BOOT** gedrückt halten, kurz **RESET** drücken, BOOT loslassen → am PC erscheint ein Laufwerk `RPI-RP2`.
3. Die Datei `hza12_test.uf2` auf dieses Laufwerk ziehen. Die Front startet neu.

## Bedienen
| Taster | Wirkung |
|---|---|
| Kanal 1–12 | Kanal ein/aus |
| HAND | alle Kanäle aus, Störung löschen |
| PROG | Selbsttest: jeder Kanal 3 s ein |

| Lichtpunkt | Bedeutung |
|---|---|
| NETZ grün | Basis versorgt und freigegeben |
| NETZ rot | Basis hat keine 230 V, Front nicht gesteckt oder Wächter hat gesperrt |
| HAND gelb | Test-Firmware läuft (immer Handbetrieb) |
| Kanal grün | Kanal ein |
| Kanal rot blinkend | wegen Überstrom abgeschaltet (über 3,5 A effektiv oder 8 A Spitze) |
| PROG-LED | leuchtet während des Wächter-Tests |

## Anzeige am PC
Ein Terminalprogramm (z. B. PuTTY, „Seriell“, Geschwindigkeit beliebig) auf die neue serielle Schnittstelle öffnen. Jede Sekunde kommt eine Zeile:

`Kanaele 005  I=  166.3 mA eff (fein, Spitze 240 mA)  Null fein/grob 2047/2048  Basis frei  Bus 29.4 V  5V 4.98 V  Kennung 1.65 V`

- **Kanaele:** eingeschaltete Kanäle als Hex-Zahl (001 = Kanal 1, 800 = Kanal 12).
- **I:** Summenstrom. Ohne Last sollten wenige mA (Rauschen) stehen.
- **Null fein/grob:** Ruhewert der beiden Messbereiche, Soll etwa 2048.
- **Kennung:** Soll etwa 1,65 V (Heizungsaktor-Basis erkannt). Ohne Basis ca. 3,3 V.

Tasten im Terminal: `1`–`9`, `a`, `b`, `c` = Kanal 1–12 umschalten · `0` = alle aus · `t` = Selbsttest · `w` = Wächter-Test (3 s keine Impulse, NETZ muss rot werden, Kanäle müssen abfallen) · `o` = 1-Wire-Fühler lesen · `?` = Hilfe.

## Reihenfolge beim ersten Muster
Siehe `docs/offene-punkte.md`, Abschnitt Erstinbetriebnahme, und vorher `docs/sicherheit.md`: **Die Grundplatine liegt im Betrieb auf Ux-Potential.** USB an der Front ist dabei erlaubt – die Front ist durch den Isolator getrennt.

## Selbst bauen
Pico SDK 2.1 und `arm-none-eabi-gcc`:
```
export PICO_SDK_PATH=/pfad/zum/pico-sdk
cmake -G Ninja -B build -DCMAKE_BUILD_TYPE=Release . && ninja -C build
```
