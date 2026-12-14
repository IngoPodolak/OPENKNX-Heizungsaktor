# Gehäuse (3D-Druck)

Aufbau nach der gemeinsamen Gehäusevorgabe der Designrichtlinie (Abschnitt „Gehäuse“): gleiche Höhen wie LED-Dimmer und Schaltaktor, Klemmenblende, runde Tastenkappen. Nach dem ersten Prototyp sind noch Anpassungen am Gehäuse möglich.

![Gehäuse](../docs/bilder/gehaeuse/01_Gesamt_vorn.png)

## Höhen (über der Hutschienen-Auflage)
| | mm |
|---|---|
| Unterkante Basisplatine | 22,0 |
| Oberkante WAGO-Klemmen = Oberfläche Klemmenblende | 39,95 |
| Schulter (Unterkante Frontteil) | 44,0 |
| Unterkante Frontplatine (24 mm über der Basis, seit 14.12.2026) | 47,6 |
| Frontfläche (Oberkante Magnetkappe) | 60,8 |

## Aufbau
- Material **schwarzes** PETG oder ASA; Beschriftung in **Weiß** als zweite Farbe, 0,2 mm Schicht, 4 Wände.
- **Unterteil:** fester Haken oben + federnde Zunge unten für die Hutschiene; 2 Senkbohrungen für Aufputz (zuerst Unterteil an die Wand, dann Elektronik einsetzen). Basisplatine liegt auf Randleisten.
- **Oberteil:** 4 × M2,5-Blechschrauben seitlich ins Unterteil; Niederhalter halten die Basis. Frontplatine (Universal-Front, 101 × 36 mm) wird an 2 Domen von hinten verschraubt und steckt mit X1 direkt auf der Basis (seit v1.2, kein Flachbandkabel). Oben und unten ist das Oberteil über den Klemmen offen; die Außenwand hat je Klemmenleiste eine Leitereinführung.
- **Klemmenblenden (oben/unten):** eigene Druckteile, 1,6 mm, flach gedruckt (Schrift oben). Sie liegen auf Leisten im Oberteil, decken die Basisplatine ab; nur die WAGO-Klemmen und der KNX-Stecker schauen heraus. Die Hebel lassen sich ganz aufschwenken. Beschriftung direkt an den Klemmen (A/N je Abgang, unten von links 0V/DQ/3V3, KNX, L L N N, Nx Nx Ux Ux). Rechts neben dem KNX-Stecker eine Griffmulde zum Abziehen. Einsetzen vor dem Aufsetzen der Kappe; sie werden vom Frontteil gehalten.
- **Tasten:** 13 runde Tastenkappen (Ø 4,4 mm, gedruckt kopfüber), im Frontdeckel geführt, Kragen unter dem Deckel; der Stößel drückt direkt auf den SMD-Taster. Keine Federzungen. Vor dem Einsetzen der Frontplatine von innen einlegen.
- **Lichtpunkte:** 14 Fenster Ø 2,2 mm (bei Bedarf mit klarem Filament füllen).
- **Servicefeld links:** PROG-LED, PROG-Taster (Stift), USB-C nach vorne, BOOT und RESET (Stift).
- **Magnetkappe:** 4 Magnete Ø 6 × 2 mm in die Kappe, 4 Stahlscheiben Ø 8 × 1 mm in die Vertiefungen des Oberteils kleben. Die Kappe hat Öffnungen für Tasten, Lichtpunkte und USB-C.

## Dateien (`gehaeuse/`)
| Datei | Inhalt |
|---|---|
| `HZA12_Gehaeuse.scad` | Parametrische Quelle (erzeugt von `gen/housing.py`); Vorschauteile `vorschau_offen`, `schnitt2d_klemme`, `schnitt2d_taste` |
| `stl/HZA12_oberteil.stl` | Oberteil |
| `stl/HZA12_unterteil.stl` | Unterteil mit Hutschienenclip und Aufputzbohrungen |
| `stl/HZA12_blende_unten.stl`, `stl/HZA12_blende_oben.stl` + `stl/HZA12_blende_schrift.stl` | Klemmenblenden schwarz + Beschriftung weiß |
| `stl/HZA12_kappe.stl` + `stl/HZA12_kappe_schrift.stl` | Magnetkappe schwarz + Beschriftung weiß |
| `stl/HZA12_tasten.stl` | 13 Tastenkappen (in Einbaulage; zum Drucken umdrehen) |
| `klemmen.json` | Klemmen- und Bauteilpositionen aus den Platinen |

Ohne Mehrfarbdrucker: Schrift-STL weglassen, Vertiefungen mit weißem Lackstift ausfüllen.

Weitere Ansichten: `docs/bilder/gehaeuse/`.
