"""Steuerleitungen der fertig verlegten Kanäle 1 (Bauform A) und 2 (Bauform B) auf alle übrigen Kanäle
gleicher Bauform kopieren (Raster 6,6 mm). So sind alle zwölf Kanäle gleich verlegt und gleich geprüft.
Aufruf: python3 kanalkopie.py <Grundplatine.kicad_pcb>   – danach finish.py, drc.py, abstand.py."""
import re, sys
import pcbnew
P = sys.argv[1]
b = pcbnew.LoadBoard(P)
pat = re.compile(r'^(SRC|DCN|G|X|Y)(\d+)$')
tmpl = {1: [], 2: []}
rm = []
for t in list(b.GetTracks()):
    m = pat.match(t.GetNetname())
    if not m or t.IsLocked():
        continue                      # gesperrt = feste Vorverlegung aus pcb.py
    k = int(m.group(2))
    if k in (1, 2):
        tmpl[k].append((t, m.group(1)))
    else:
        rm.append(t)
nets = {(pre, k): b.FindNet(f'{pre}{k}') for pre in ('SRC', 'DCN', 'G', 'X', 'Y') for k in range(1, 13)}
for t in rm:
    b.Remove(t)
n = 0
for k in range(3, 13):
    src = 1 if k % 2 == 1 else 2
    dx = pcbnew.FromMM(6.6 * (k - src))
    for t, pre in tmpl[src]:
        c = t.Duplicate()
        c.Move(pcbnew.VECTOR2I(dx, 0))
        c.SetNet(nets[(pre, k)])
        b.Add(c)
        n += 1
b.Save(P)
print('kopiert', n)
