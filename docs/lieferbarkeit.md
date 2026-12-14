# Lieferbarkeit der Bauteile

> Stand 14.12.2026. Die Zahlen stammen von den LCSC-Produktseiten; die abgerufenen Seiten waren teils einige Tage bis Wochen alt.
> **Vor der Bestellung im JLCPCB-Bestückungsassistenten den Bestand ansehen** – fehlt ein Teil, dort „Pre-order“/„Global Sourcing“ wählen oder den Ersatztyp aus der Tabelle eintragen.

| Bauteil | LCSC | Bestand zuletzt | Ersatz / Hinweis |
|---|---|---|---|
| Isolator ISO7762FDWR | C5216457 | **ca. 67**, auf einer Seite „nicht lagernd“ | Chipanalog **CA-IS3762LW** (C528660, ca. 1.200, gleiche Pinbelegung, Ruhepegel low, breites SOIC-16) |
| Triac BT137S-600D (12 Stück) | C256458 | **45** (15.10.) | reicht für 3 Platinen. Ersatz nur mit Zündstrom ≤ 5 mA (Logic-Level, „D“); BT137S-600E (10 mA) liegt zu nah an den 12 mA des Treibers |
| Treiber TLC5925IPWR | C527433 | **36** (04.10.) | kein pinkompatibler Ersatz im TSSOP-24; bei fehlendem Bestand „Pre-order“ |
| Wächter SN74LVC1G123DCT | C2652523 | nicht nachgesehen | – |

Die übrigen Teile sind Standardteile; ihre LCSC-Nummern stehen in `fertigung/HZA12_Base/HZA12_Base_BOM_JLCPCB.csv`.
