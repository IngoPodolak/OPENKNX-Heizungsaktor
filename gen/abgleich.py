"""Abgleich Platine <-> design.py: Netz an jedem Pad, Footprint, Lage, Seite und Drehung jedes Bauteils.
Aufruf: python3 abgleich.py   (prüft die Grundplatine, Rückgabewert 1 bei Abweichungen)"""
import sys
import pcbnew
import design
from design import PT
from paths import pcb_path

bad = 0
for B in (design.base_board(),):   # die Front liegt seit v3.0 in common/controllerfront/kicad (eigener Generator)
    brd = pcbnew.LoadBoard(str(pcb_path(B.name)))
    fps = {f.GetReference(): f for f in brd.GetFootprints()}
    n = 0
    for c in B.comps:
        f = fps.pop(c.ref, None)
        if f is None:
            print(B.name, c.ref, 'fehlt auf der Platine'); bad += 1; continue
        want = PT[c.part]['fp'].split(':')[1]
        if str(f.GetFPID().GetLibItemName()) != want:
            print(B.name, c.ref, 'Footprint', f.GetFPID().GetLibItemName(), 'statt', want); bad += 1
        x, y, rot, side = c.pos
        p = f.GetPosition()
        px, py = p.x / 1e6 - 30, p.y / 1e6 - 30
        d = max(abs(px - x), abs(py - y))
        if (side == 'B') != f.IsFlipped() or abs((f.GetOrientationDegrees() - rot + 180) % 360 - 180) > 0.1 or d > 1.5:
            print(B.name, c.ref, 'Lage', round(px, 2), round(py, 2), f.GetOrientationDegrees(),
                  'B' if f.IsFlipped() else 'F', 'statt', c.pos); bad += 1
        elif d > 0.011:      # von pcb.py beim Entzerren der Bestückung verschoben
            print('  Hinweis:', B.name, c.ref, 'um', round(d, 2), 'mm gegenüber design.py verschoben')
        for pad in f.Pads():
            w = c.nets.get(pad.GetNumber(), '')
            if pad.GetNetname() != w:
                print(B.name, c.ref, 'Pad', pad.GetNumber(), repr(pad.GetNetname()), 'statt', repr(w)); bad += 1
            n += 1
    for r in fps:
        print(B.name, r, 'nicht in design.py'); bad += 1
    print(B.name, len(B.comps), 'Bauteile,', n, 'Pads geprüft')
print('Abweichungen:', bad)
sys.exit(1 if bad else 0)
