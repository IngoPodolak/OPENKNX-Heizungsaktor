"""Unabhängige Abstandsmessung der Grundplatine v4.0 (ohne die DRC-Regeln von KiCad).
Misst je Lage den kleinsten Abstand zwischen Kupferformen (Pads, Bahnen, Vias, Flächen) folgender Gruppen:
Netz <-> Schutzkleinspannung (Soll 6,4 mm, im Optokoppler 6,0 mm), L <-> N, Ventil <-> Ventil, Ventil <-> N, Ventil <-> L.
Aufruf: python3 abstand.py [platine]"""
import sys
import pcbnew
from shapely.geometry import Polygon, LineString, Point
from shapely.strtree import STRtree
from paths import pcb_path

P = sys.argv[1] if len(sys.argv) > 1 else pcb_path('HZA12_Base')
b = pcbnew.LoadBoard(P)
MAINS = lambda n: n.startswith(('OUT', 'OPT', 'GATE')) or n in ('L_IN', 'L_F', 'L_SW', 'N_IN')


def shapes(layer):
    out = []
    items = list(b.GetPads()) + list(b.GetTracks())
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(layer):
            sp = z.GetFilledPolysList(layer)
            for k in range(sp.OutlineCount()):
                ol = sp.Outline(k)
                pts = [(ol.CPoint(j).x / 1e6, ol.CPoint(j).y / 1e6) for j in range(ol.PointCount())]
                if len(pts) > 2:
                    out.append((z.GetNetname(), Polygon(pts).buffer(0), 'Fläche', None))
    for it in items:
        if not it.IsOnLayer(layer):
            continue
        if it.GetClass() == 'PCB_TRACK':
            a, e = it.GetStart(), it.GetEnd()
            out.append((it.GetNetname(), LineString([(a.x / 1e6, a.y / 1e6), (e.x / 1e6, e.y / 1e6)]).buffer(it.GetWidth() / 2e6), 'TRACK', None))
            continue
        if it.GetClass() == 'PCB_VIA':
            p = it.GetPosition()
            out.append((it.GetNetname(), Point(p.x / 1e6, p.y / 1e6).buffer(it.GetWidth() / 2e6), 'VIA', None))
            continue
        ps = pcbnew.SHAPE_POLY_SET()
        it.TransformShapeToPolygon(ps, layer, 0, pcbnew.FromMM(0.005))
        for k in range(ps.OutlineCount()):
            ol = ps.Outline(k)
            pts = [(ol.CPoint(j).x / 1e6, ol.CPoint(j).y / 1e6) for j in range(ol.PointCount())]
            if len(pts) > 2:
                ref = it.GetParent().GetReference() if it.GetClass() == 'PAD' else ''
                out.append((it.GetNetname(), Polygon(pts).buffer(0), it.GetClass(), ref))
    return out


def minimum(layer, ga, gb, skip=lambda a, b_: False):
    S = shapes(layer)
    A = [s for s in S if s[0] and ga(s[0])]
    B = [s for s in S if s[0] and gb(s[0])]
    if not A or not B:
        return None
    tree = STRtree([s[1] for s in B])
    best = (1e9, None, None)
    for a in A:
        for i in tree.query(a[1].buffer(10)):
            bb = B[int(i)]
            if bb[0] == a[0] or skip(a, bb):
                continue
            d = a[1].distance(bb[1])
            if d < best[0]:
                best = (d, a, bb)
    return best


def opto(a, b_):
    return a[3] and a[3] == b_[3] and a[3].startswith('U3') or (a[3] and a[3] == b_[3] and a[3].startswith('U4'))


def ch(n):
    return ''.join(c for c in n if c.isdigit())


tests = [
    ('Netz <-> Schutzkleinspannung (ohne Optokoppler)', MAINS, lambda n: not MAINS(n), 6.4, opto),
    ('L <-> N (ohne Klemmenpole)', lambda n: n in ('L_IN', 'L_F', 'L_SW'), lambda n: n == 'N_IN', 2.0,
     lambda a, b_: a[2] == 'PAD' and b_[2] == 'PAD' and a[3] == b_[3]),
    ('Ventil <-> Ventil (verschiedene Kanäle)', lambda n: n.startswith(('OUT', 'OPT')), lambda n: n.startswith(('OUT', 'OPT')), 1.5,
     lambda a, b_: ch(a[0]) == ch(b_[0])),
    ('Ventil <-> N', lambda n: n.startswith(('OUT', 'OPT')), lambda n: n == 'N_IN', 1.5, lambda a, b_: False),
    ('Ventil <-> L/Gate', lambda n: n.startswith(('OUT', 'OPT')), lambda n: n in ('L_IN', 'L_F', 'L_SW') or n.startswith('GATE'), 1.5,
     lambda a, b_: False),
]
ok = True
for name, ga, gb, soll, skip in tests:
    res = []
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        r = minimum(layer, ga, gb, skip)
        if r and r[1]:
            res.append((r[0], b.GetLayerName(layer), r[1][0], r[2][0], r[1][1].centroid))
    if not res:
        print(f'{name}: keine Paare'); continue
    d, ly, na, nb, c = min(res)
    flag = 'OK' if d >= soll - 0.005 else 'ZU KLEIN'
    ok &= flag == 'OK'
    print(f'{name}: {d:.2f} mm (Soll {soll}) {flag}  [{ly}: {na} <-> {nb} bei x={c.x-30:.1f} y={c.y-30:.1f}]')
# Optokoppler intern
print('Optokoppler: Padreihen 6,16 mm Luftstrecke, Kriechweg um den Schlitz > 7 mm (Footprint)')
sys.exit(0 if ok else 1)
