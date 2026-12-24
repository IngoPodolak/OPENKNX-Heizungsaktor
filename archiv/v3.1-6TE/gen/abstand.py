"""Unabhängige Abstandsmessung: kleinster Kupferabstand zwischen Netzgruppen (je Lage), inkl. Zonenfüllung.
Aufruf: python3 abstand.py ../leistung/HZA12_Base.kicad_pcb"""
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
# Grundplatine v2.0 (Triac): die Logik liegt auf Ux-Potential.
#   KNX   = KNX-Insel (SELV)                -> 8 mm zu allem anderen (ausser im Isolator U5)
#   NETZ  = Netzteil-Eingang L/N            -> 6 mm zu allem anderen
#   HV    = Nx und die Abgänge              -> 1,5 mm zu allem anderen und untereinander (Klemmenraster 1,6 mm)
#   UX_IN <-> NX (vor der Sicherung)        -> 2 mm
#   L_IN/L_F <-> N_IN                       -> 2 mm
real = lambda n: not n.startswith('NC_')
mind(lambda n: nc(n) == 'KNX', lambda n: nc(n) != 'KNX' and real(n), 'KNX-Insel  <->  alles andere (Soll 8 mm; im Isolator U5 dessen Gehäuseabstand)', 6)
mind(lambda n: nc(n) == 'NETZ', lambda n: nc(n) != 'NETZ' and real(n), 'Netzteil-Eingang L/N  <->  alles andere (Soll 6 mm)', 4)
mind(lambda n: nc(n) == 'HV', lambda n: nc(n) != 'HV' and real(n), 'Nx/Abgänge  <->  Logik und Ux (Soll 1,5 mm)', 6)
mind(lambda n: nc(n) == 'HV', lambda n: nc(n) == 'HV', 'Abgang <-> Abgang / Nx (Soll 1,5 mm)', 4)
mind(lambda n: n == 'UX_IN', lambda n: n == 'NX', 'Ux-Zuleitung vor der Sicherung  <->  Nx (Soll 2 mm; Klemmenraster 1,6 mm)', 3)
mind(lambda n: n in ('L_IN', 'L_F'), lambda n: n == 'N_IN', 'Netz L  <->  Netz N (Soll 2 mm; Klemmenraster 1,6 mm)', 6)
for n in ('UX_IN', 'UX_FU', 'UX_F', 'NX', 'OUT1', 'OUT2', 'L_IN', 'N_IN', 'L_F', '+5V', 'V5_RAW', 'KNX_P', 'KNX_N'):
    print('  Breite', n, sorted(W.get(n, [])))
