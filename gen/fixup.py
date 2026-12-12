"""Ausbessern nach Freerouting: fehlende Verbindungen mit eigenem Router ergänzen; wenn das nicht reicht,
Umgebung aufreißen und mit den fehlenden Netzen zuerst neu routen. Jeder Schritt läuft in einem eigenen Prozess
(pcbnew verträgt mehrfaches Laden im selben Prozess schlecht)."""
import sys, json, subprocess, os
HERE = os.path.dirname(os.path.abspath(__file__))


def step_route(p, which, first):
    import autoroute, design
    B = design.base_board() if which == 'base' else design.front_board()
    f = autoroute.run(p, B.netclass, first=tuple(first), log=lambda *a: None, skip=('GND', 'GNDK'))
    print(json.dumps([[c[0]] + [str(x) for x in c[1:]] for c in f]))


def step_rip(p, failed):
    import pcbnew
    M = pcbnew.FromMM
    b = pcbnew.LoadBoard(p)
    refs = set(x.split('.')[0] for c in failed for x in c[1:] if '.' in x)
    boxes = []
    for r in refs:
        fp = b.FindFootprintByReference(r)
        if fp is None:
            continue
        g = fp.GetBoundingBox(False, False)
        boxes.append((g.GetX() - M(2), g.GetY() - M(2), g.GetRight() + M(2), g.GetBottom() + M(2)))

    def hit(t):
        bb = t.GetBoundingBox()
        return any(not (bb.GetRight() < x0 or bb.GetX() > x1 or bb.GetBottom() < y0 or bb.GetY() > y1) for x0, y0, x1, y1 in boxes)
    nets = set(t.GetNetname() for t in b.GetTracks() if not t.IsLocked() and t.GetNetname() not in ('GND', 'GNDK') and hit(t))
    for t in [t for t in b.GetTracks() if not t.IsLocked() and t.GetNetname() in nets]:
        b.Remove(t)
    b.Save(p)
    print(json.dumps(sorted(nets)))


def run(*a):
    r = subprocess.run([sys.executable, os.path.join(HERE, 'fixup.py')] + list(a), capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if l.startswith('[')]
    if not lines:
        print(r.stderr[-1500:])
        raise SystemExit(1)
    return json.loads(lines[-1])


if __name__ == '__main__':
    p, which = sys.argv[1], sys.argv[2]
    if len(sys.argv) > 3 and sys.argv[3] == 'route':
        step_route(p, which, json.loads(sys.argv[4]))
    elif len(sys.argv) > 3 and sys.argv[3] == 'rip':
        step_rip(p, json.loads(sys.argv[4]))
    else:
        f = run(p, which, 'route', '[]')
        for it in range(5):
            if not f:
                print('alles verbunden nach Runde', it)
                break
            nets = run(p, which, 'rip', json.dumps(f))
            first = list(dict.fromkeys([c[0] for c in f] + nets))
            f2 = run(p, which, 'route', json.dumps(first))
            print('Runde', it, 'fehlend vorher', len(f), 'nachher', len(f2), [c[0] for c in f2][:8], flush=True)
            f = f2
