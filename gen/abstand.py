"""Unabhängige Abstandsmessung: kleinster Kupferabstand zwischen Netzgruppen (je Lage), inkl. Zonenfüllung."""
import sys, json, pcbnew, itertools
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
p = sys.argv[1]
b = pcbnew.LoadBoard(p)
pro = json.load(open(p.replace('.kicad_pcb', '.kicad_pro')))
cls = {}
ns = pro['net_settings']
for pat in ns.get('netclass_patterns', []):
    cls[pat['pattern']] = pat['netclass']
def nc(n): return cls.get(n, 'Default')
F, B = pcbnew.F_Cu, pcbnew.B_Cu
geo = {F: {}, B: {}}
def add(l, net, g):
    if net: geo[l].setdefault(net, []).append(g)
def sp2poly(sp):
    out = []
    for k in range(sp.OutlineCount()):
        o = sp.Outline(k)
        out.append(Polygon([(o.CPoint(j).x/1e6-30, o.CPoint(j).y/1e6-30) for j in range(o.PointCount())]).buffer(0))
    return out
for pad in b.GetPads():
    for l in (F, B):
        if pad.IsOnLayer(l):
            sp = pad.GetEffectivePolygon()
            for g in sp2poly(sp): add(l, pad.GetNetname() or ('NC_'+pad.GetParent().GetReference()+'_'+pad.GetNumber()), g)
W = {}
for t in b.GetTracks():
    n = t.GetNetname()
    if t.GetClass() == 'PCB_VIA':
        q = t.GetPosition(); g = Point(q.x/1e6-30, q.y/1e6-30).buffer(t.GetWidth()/2e6)
        add(F, n, g); add(B, n, g)
    else:
        s, e = t.GetStart(), t.GetEnd()
        g = LineString([(s.x/1e6-30, s.y/1e6-30), (e.x/1e6-30+1e-7, e.y/1e6-30)]).buffer(t.GetWidth()/2e6)
        add(t.GetLayer(), n, g); W.setdefault(n, set()).add(round(t.GetWidth()/1e6, 2))
for i in range(b.GetAreaCount()):
    z = b.GetArea(i)
    if z.GetIsRuleArea(): continue
    for l in (F, B):
        if z.IsOnLayer(l):
            for g in sp2poly(z.GetFilledPolysList(l)): add(l, z.GetNetname(), g)
U = {l: {n: unary_union(v) for n, v in geo[l].items()} for l in geo}
def group(l, f): 
    return {n: g for n, g in U[l].items() if f(n)}
def mind(A, Bq, lab, top=4):
    res = []
    for l in (F, B):
        a = {n: g for n, g in U[l].items() if A(n)}; c = {n: g for n, g in U[l].items() if Bq(n)}
        for n1, g1 in a.items():
            for n2, g2 in c.items():
                if n1 == n2: continue
                d = g1.distance(g2)
                if d < 12:
                    from shapely.ops import nearest_points
                    q = nearest_points(g1, g2)[0]
                    res.append((round(d, 2), 'F' if l == F else 'B', n1, n2, round(q.x, 1), round(q.y, 1)))
    res.sort(); print(lab); [print('   ', r) for r in res[:top]]
mode = sys.argv[2] if len(sys.argv) > 2 else 'base'
if mode == 'base':
    hv = lambda n: nc(n) in ('HV', 'FLOAT', 'NETZ'); lv = lambda n: nc(n) in ('Default', 'KNX') and not n.startswith('NC_')
    mind(hv, lv, 'Netz/Ux  <->  Kleinspannung (Soll 8 mm; in Bauteilen deren Gehäuseabstand)', 8)
    mind(lambda n: nc(n) == 'NETZ', lambda n: nc(n) in ('HV', 'FLOAT'), 'L/N  <->  Ux/Kanäle (Regel 4 mm)', 5)
    mind(lambda n: nc(n) == 'KNX', lambda n: nc(n) == 'Default' and not n.startswith('NC_'), 'KNX  <->  Basis-Kleinspannung (Regel 2 mm)', 5)
    def ch(n):
        import re
        m = re.match(r'(OUT|DCP|DCN|SRC|G|X|Y)(\d+)$', n); return int(m.group(2)) if m else None
    res = []
    for l in (F, B):
        items = [(n, g) for n, g in U[l].items() if nc(n) in ('HV', 'FLOAT')]
        for (n1, g1), (n2, g2) in itertools.combinations(items, 2):
            c1, c2 = ch(n1), ch(n2)
            if c1 is not None and c1 == c2: continue        # innerhalb eines Kanals getrennt bewertet
            d = g1.distance(g2)
            if d < 3: res.append((round(d, 2), 'F' if l == F else 'B', n1, n2))
    res.sort(); print('Kanal <-> Nachbarkanal / Ux / Nx (Funktionsisolierung)'); [print('   ', r) for r in res[:8]]
    res = []
    for l in (F, B):
        items = [(n, g) for n, g in U[l].items() if nc(n) in ('HV', 'FLOAT') and ch(n) == 1]
        for (n1, g1), (n2, g2) in itertools.combinations(items, 2):
            res.append((round(g1.distance(g2), 2), n1, n2))
    res.sort(); print('innerhalb Kanal 1'); [print('   ', r) for r in res[:8]]
    for n in ('UX_IN', 'UX_FU', 'UX_F', 'NX', 'OUT1', 'OUT7', 'DCP1', 'DCN1', 'SRC1', 'L_IN', 'N_IN', 'L_F', '+5V', 'V5_RAW', 'KNX_P', 'KNX_N'):
        print('  Breite', n, sorted(W.get(n, [])))
if mode == 'hv':
    import re
    from shapely.ops import nearest_points
    def kind(n):
        m = re.match(r'(DCN|SRC|G|X|Y)(\d+)$', n)
        if m: return ('FL', int(m.group(2)))
        if n in ('UX_IN', 'UX_FU', 'UX_F'): return ('UX', 0)
        return ('HV', n)
    res = []
    for l in (F, B):
        items = [(n, g) for n, g in U[l].items() if nc(n) in ('HV', 'FLOAT')]
        for (n1, g1), (n2, g2) in itertools.combinations(items, 2):
            k1, k2 = kind(n1), kind(n2)
            if k1 == k2: continue
            d = g1.distance(g2)
            if d < float(sys.argv[3]):
                q = nearest_points(g1, g2)[0]
                res.append((round(d, 2), 'F' if l == F else 'B', n1, n2, round(q.x, 2), round(q.y, 2)))
    res.sort(); print(len(res)); [print('   ', r) for r in res]
