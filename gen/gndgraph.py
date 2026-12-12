"""Findet getrennte Teile eines Netzes (Pads, Bahnen, Vias, Zonenstücke) – Diagnose."""
import sys, pcbnew
from shapely.geometry import Polygon, Point, LineString
b = pcbnew.LoadBoard(sys.argv[1]); NET = sys.argv[2] if len(sys.argv) > 2 else 'GND'
F, B = pcbnew.F_Cu, pcbnew.B_Cu
items = []   # (name, layers, geom)
for p in b.GetPads():
    if p.GetNetname() != NET: continue
    poly = p.GetEffectivePolygon()
    o = poly.Outline(0); g = Polygon([(o.CPoint(j).x/1e6, o.CPoint(j).y/1e6) for j in range(o.PointCount())])
    L = {l for l in (F, B) if p.IsOnLayer(l)}
    items.append((p.GetParent().GetReference()+'.'+p.GetNumber(), L, g))
for t in b.GetTracks():
    if t.GetNetname() != NET: continue
    if t.GetClass() == 'PCB_VIA':
        q = t.GetPosition(); items.append(('via', {F, B}, Point(q.x/1e6, q.y/1e6).buffer(t.GetWidth()/2e6)))
    else:
        s, e = t.GetStart(), t.GetEnd()
        ls = LineString([(s.x/1e6, s.y/1e6), (e.x/1e6+1e-6, e.y/1e6)]).buffer(t.GetWidth()/2e6)
        items.append(('trk', {t.GetLayer()}, ls))
for i in range(b.GetAreaCount()):
    z = b.GetArea(i)
    if z.GetIsRuleArea() or z.GetNetname() != NET: continue
    for l in (F, B):
        if not z.IsOnLayer(l): continue
        sp = z.GetFilledPolysList(l)
        for k in range(sp.OutlineCount()):
            o = sp.Outline(k)
            items.append(('zone%d' % k, {l}, Polygon([(o.CPoint(j).x/1e6, o.CPoint(j).y/1e6) for j in range(o.PointCount())]).buffer(0)))
n = len(items); par = list(range(n))
def f(a):
    while par[a] != a: par[a] = par[par[a]]; a = par[a]
    return a
for i in range(n):
    for j in range(i+1, n):
        if items[i][1] & items[j][1] and items[i][2].intersects(items[j][2]):
            par[f(i)] = f(j)
groups = {}
for i in range(n): groups.setdefault(f(i), []).append(i)
gs = sorted(groups.values(), key=len, reverse=True)
print('Teile:', len(gs))
for g in gs[1:]:
    print([ (items[i][0], [round(v-30, 2) for v in items[i][2].bounds]) for i in g][:8])
