"""Ausbessern: Umgebung fehlender Verbindungen aufreißen und neu routen (fehlende Netze zuerst)."""
import sys, pcbnew, autoroute, design
p, which = sys.argv[1], sys.argv[2]
B = design.base_board() if which == 'base' else design.front_board()
M = pcbnew.FromMM
for it in range(6):
    b = pcbnew.LoadBoard(p)
    # find unrouted connections via own router dry info: use DRC-free approach: route and see failures
    f = autoroute.run(p, B.netclass, first=(), log=lambda *a: None, skip=('GND',))
    if not f:
        print('alles verbunden nach', it); break
    b = pcbnew.LoadBoard(p)
    refs = set(x.split('.')[0] for c in f for x in c[1:])
    xs, ys = [], []
    boxes = []
    for r in refs:
        g = b.FindFootprintByReference(r).GetBoundingBox(False, False)
        boxes.append((g.GetX() - M(2), g.GetY() - M(2), g.GetRight() + M(2), g.GetBottom() + M(2)))
    def hit(t):
        bb = t.GetBoundingBox()
        return any(not (bb.GetRight() < x0 or bb.GetX() > x1 or bb.GetBottom() < y0 or bb.GetY() > y1) for x0, y0, x1, y1 in boxes)
    nets = set(t.GetNetname() for t in b.GetTracks() if not t.IsLocked() and t.GetNetname() != 'GND' and hit(t))
    for t in [t for t in b.GetTracks() if not t.IsLocked() and t.GetNetname() in nets]:
        b.Remove(t)
    b.Save(p)
    failed = [c[0] for c in f]
    first = tuple(dict.fromkeys(failed + sorted(nets)))
    f2 = autoroute.run(p, B.netclass, first=first, log=lambda *a: None, skip=('GND',))
    print('Runde', it, 'fehlend vorher', failed, 'nachher', [c[0] for c in f2], flush=True)
    if not f2:
        break
