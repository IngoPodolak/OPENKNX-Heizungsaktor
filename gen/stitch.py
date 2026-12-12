"""Inseln einer GND-Zone mit Durchkontaktierungen an die Gegenlage anbinden."""
import pcbnew, sys
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
MM = pcbnew.FromMM
p = sys.argv[1]
b = pcbnew.LoadBoard(p)
NETNAME = sys.argv[2] if len(sys.argv) > 2 else 'GND'
gnd = b.FindNet(NETNAME)

def polys(layer):
    out = []
    for i in range(b.GetAreaCount()):
        z = b.GetArea(i)
        if z.GetNetname() != NETNAME or not z.IsOnLayer(layer):
            continue
        sp = z.GetFilledPolysList(layer)
        for k in range(sp.OutlineCount()):
            ol = sp.Outline(k)
            pts = [(ol.CPoint(j).x / 1e6, ol.CPoint(j).y / 1e6) for j in range(ol.PointCount())]
            holes = []
            for h in range(sp.HoleCount(k)):
                hl = sp.Hole(k, h)
                holes.append([(hl.CPoint(j).x / 1e6, hl.CPoint(j).y / 1e6) for j in range(hl.PointCount())])
            if len(pts) > 2:
                out.append(Polygon(pts, holes).buffer(0))
    return out

added = 0
for la, lb in ((pcbnew.F_Cu, pcbnew.B_Cu), (pcbnew.B_Cu, pcbnew.F_Cu)):
    A = polys(la)
    other = unary_union(polys(lb))
    vias = [Point(t.GetPosition().x / 1e6, t.GetPosition().y / 1e6) for t in b.GetTracks()
            if t.GetClass() == 'PCB_VIA' and t.GetNetname() == NETNAME]
    big = max(A, key=lambda q: q.area)
    for isl in A:
        if isl is big or isl.area < 0.5:
            continue
        if any(isl.contains(v) for v in vias):
            continue
        cand = isl.buffer(-0.32).intersection(other.buffer(-0.32))
        if cand.is_empty:
            print('keine Stelle fuer Insel', isl.bounds)
            continue
        pt = cand.representative_point()
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(pcbnew.VECTOR2I(MM(pt.x), MM(pt.y)))
        v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(gnd)
        b.Add(v); added += 1
f = pcbnew.ZONE_FILLER(b)
f.Fill(b.Zones())
b.Save(p)
print('vias added', added)

# kleine, nicht anbindbare Inseln (Splitter < 2 mm²) aus der Füllung entfernen
b = pcbnew.LoadBoard(p)
removed = 0
for i in range(b.GetAreaCount()):
    z = b.GetArea(i)
    if z.GetNetname() != NETNAME:
        continue
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        if not z.IsOnLayer(layer):
            continue
        sp = z.GetFilledPolysList(layer)
        n = sp.OutlineCount()
        areas = []
        for k in range(n):
            ol = sp.Outline(k)
            pts = [(ol.CPoint(j).x / 1e6, ol.CPoint(j).y / 1e6) for j in range(ol.PointCount())]
            areas.append(Polygon(pts).area if len(pts) > 2 else 0)
        big = max(range(n), key=lambda k: areas[k]) if n else -1
        vias = [t for t in b.GetTracks() if t.GetClass() == 'PCB_VIA' and t.GetNetname() == NETNAME]
        gp = [Point(pd.GetPosition().x / 1e6, pd.GetPosition().y / 1e6) for pd in b.GetPads() if pd.GetNetname() == NETNAME and pd.GetAttribute() != pcbnew.PAD_ATTRIB_PTH]
        for k in reversed(range(n)):
            if k == big or areas[k] >= 2.0:
                continue
            ol = sp.Outline(k)
            pts = [(ol.CPoint(j).x / 1e6, ol.CPoint(j).y / 1e6) for j in range(ol.PointCount())]
            poly = Polygon(pts)
            if any(poly.contains(Point(v.GetPosition().x / 1e6, v.GetPosition().y / 1e6)) for v in vias):
                continue
            if any(poly.distance(q) < 1.2 for q in gp):
                continue
            sp.DeletePolygon(k)
            removed += 1
        z.SetFilledPolysList(layer, sp)
b.Save(p)
print('slivers removed', removed)
