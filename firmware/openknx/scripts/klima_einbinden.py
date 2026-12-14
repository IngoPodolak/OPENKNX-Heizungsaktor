#!/usr/bin/env python3
"""Passt die Vorlage von OFM-ClimateControl (lib/OFM-ClimateControl) an den Heizungsaktor an; mehrfach aufrufbar.

- Reserve-Objekt %K49%: jeder Raum bekommt einen festen Block von 50 Objektnummern (Raum n = 400 + 50·(n-1)).
- Objekttexte wie bei allen Geräten der Familie: "Raum 3: Bad Raumtemperatur", "Raum 3: Bad System 1 Pulsweitenmodulation".
Aufruf: python3 scripts/klima_einbinden.py   (im Ordner firmware/openknx; abhaengigkeiten.sh ruft es auf)
"""
import re
from pathlib import Path

t = Path(__file__).resolve().parent.parent / "lib/OFM-ClimateControl/src/ClimateControl.templ.xml"
s = t.read_text(encoding="utf-8")
MARK = "<!-- klima_einbinden.py -->"
if MARK not in s:
    i = s.index("<ComObjectTable>") + len("<ComObjectTable>")
    s = (s[:i] + f'\n{MARK}<ComObject Id="%AID%_O-%TT%%CC%999" Name="C%C%Reserve" Number="%K49%" ObjectSize="1 Bit" Text="Reserve" '
         'FunctionText="Reserve" ReadFlag="Disabled" WriteFlag="Disabled" CommunicationFlag="Disabled" TransmitFlag="Disabled" '
         'UpdateFlag="Disabled" ReadOnInitFlag="Disabled" DatapointType="DPST-1-1" />' + s[i:])
    pat = re.compile(r'\bText="\{\{0:HVAC[^}]*?\}\}:\s*([^"]*)"')
    def ref(m):
        el = m.group(0)
        t2 = pat.search(el)
        if not t2:
            return el
        sysm = re.search(r"Kühl-/Heizsystem (\d)", t2.group(0))
        obj = (f"System {sysm.group(1)} " if sysm else "") + t2.group(1).strip()
        el = re.sub(r'\s+FunctionText="[^"]*"', "", el)
        return pat.sub(f'Text="Raum %C%: {{{{0:}}}} {obj}" FunctionText="Raum %C%"', el)
    s = re.sub(r"<ComObjectRef\s[^>]*>", ref, s)
    t.write_text(s, encoding="utf-8")
    print("ok  OFM-ClimateControl angepasst")
else:
    print("ok  OFM-ClimateControl bereits angepasst")
