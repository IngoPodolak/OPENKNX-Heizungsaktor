"""Freerouting-Ergebnis (.ses) in eine KiCad-Platine übernehmen (ohne GUI)."""
import sys, re, pcbnew
pcb, ses = sys.argv[1], sys.argv[2]
txt = open(ses).read()
tok = re.findall(r'\(|\)|"[^"]*"|[^\s()]+', txt)
def parse(i):
    out = []
    while i < len(tok):
        t = tok[i]
        if t == '(':
            sub, i = parse(i + 1); out.append(sub)
        elif t == ')':
            return out, i + 1
        else:
            out.append(t.strip('"')); i += 1
    return out, i
tree, _ = parse(0)
def find(n, key):
    for x in n:
        if isinstance(x, list):
            if x and x[0] == key: yield x
            yield from find(x, key)
res = 10000.0
for r in find(tree, 'resolution'):
    res = {'um': 1000.0, 'mm': 1.0}[r[1]] * float(r[2]) if False else (1000.0 * float(r[2]) if r[1] == 'um' else float(r[2]))
b = pcbnew.LoadBoard(pcb)
MM = lambda v: pcbnew.FromMM(v)
L = {'F.Cu': pcbnew.F_Cu, 'B.Cu': pcbnew.B_Cu}
nw = nv = 0
for net in find(tree, 'net'):
    name = net[1]
    ni = b.FindNet(name)
    if ni is None: continue
    for w in [x for x in net if isinstance(x, list) and x[0] == 'wire']:
        if any(isinstance(y, list) and y[0] == 'type' and y[1] in ('protect', 'fix') for y in w): continue
        path = [y for y in w if isinstance(y, list) and y[0] == 'path'][0]
        lay, wid = path[1], float(path[2]) / res
        pts = [(float(path[k]) / res, -float(path[k + 1]) / res) for k in range(3, len(path) - 1, 2)]
        for a, c in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(MM(a[0]), MM(a[1]))); t.SetEnd(pcbnew.VECTOR2I(MM(c[0]), MM(c[1])))
            t.SetWidth(MM(wid)); t.SetLayer(L[lay]); t.SetNet(ni); b.Add(t); nw += 1
    for v in [x for x in net if isinstance(x, list) and x[0] == 'via']:
        if any(isinstance(y, list) and y[0] == 'type' and y[1] in ('protect', 'fix') for y in v): continue
        m = re.search(r'_(\d+):(\d+)_um', v[1])
        d, dr = (int(m.group(1)) / 1000, int(m.group(2)) / 1000) if m else (0.6, 0.3)
        o = pcbnew.PCB_VIA(b); o.SetPosition(pcbnew.VECTOR2I(MM(float(v[2]) / res), MM(-float(v[3]) / res)))
        o.SetWidth(MM(d)); o.SetDrill(MM(dr)); o.SetNet(ni); b.Add(o); nv += 1
b.Save(pcb)
print('Leiterbahnen', nw, 'Vias', nv)
