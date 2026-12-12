# Gehäuse (3D-Druck)

- Material **schwarzes** PETG oder ASA; Beschriftung in **Weiß** als zweite Farbe, 0,2 mm Schicht, 4 Wände. Oberteil auf der Frontseite (Buckel nach unten) drucken, Unterteil flach, Kappe mit Sichtseite nach unten.
- Unterteil: fester Haken oben + federnde Zunge unten für die Hutschiene; 2 Senkbohrungen für Aufputz (zuerst Unterteil an die Wand, dann Elektronik einsetzen).
- Oberteil und Unterteil mit 4 × M2,5-Blechschrauben seitlich verschrauben; Basisplatine liegt auf Randleisten im Unterteil und wird von Niederhaltern im Oberteil gehalten; Frontplatine wird an 2 Domen von hinten verschraubt und liegt oben/unten an Stufen an. Verbindung Front ↔ Basis über ein 14-poliges Flachbandkabel.
- Tasten als federnde Zungen mit Stößel im Oberteil; 14 Lichtpunkt-Fenster Ø 2,2 mm (bei Bedarf mit klarem Filament füllen).
- Servicefeld links: PROG-LED, PROG-Taster (Stift), USB-C nach vorne, BOOT und RESET (Stift).
- KNX-Klemme unten rechts in der Schulter von vorne steckbar, Busleitung von unten.
- Magnetkappe: 4 Magnete Ø 6 × 2 mm in die Kappe, 4 Stahlscheiben Ø 8 × 1 mm in die Vertiefungen des Oberteils kleben. Die Kappe hat Öffnungen für Tasten, Lichtpunkte und USB-C – alles bleibt bei aufgesetzter Kappe bedienbar.
- Hebelschlitze in der Schulter, Drahteinführung von oben/unten, Beschriftung eingeprägt.

## Dateien (`gehaeuse/`)
| Datei | Inhalt |
|---|---|
| `HZA12_Gehaeuse.scad` | Parametrische Quelle (erzeugt von `gen/housing.py`) |
| `stl/HZA12_oberteil.stl` + `stl/HZA12_oberteil_schrift.stl` | Oberteil schwarz + Beschriftung weiß (als zwei Körper eines Objekts laden) |
| `stl/HZA12_kappe.stl` + `stl/HZA12_kappe_schrift.stl` | Magnetkappe schwarz + Beschriftung weiß |
| `stl/HZA12_unterteil.stl` | Unterteil mit Hutschienenclip und Aufputzbohrungen |
| `klemmen.json` | Klemmenpositionen aus der Platine (für Schlitze und Beschriftung) |

Ohne Mehrfarbdrucker: Schrift-STL weglassen, Vertiefungen mit weißem Lackstift ausfüllen.
