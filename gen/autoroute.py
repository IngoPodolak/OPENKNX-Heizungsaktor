"""Grid maze autorouter driver for KiCad 7 boards (uses librouter.so)."""
from paths import GEN, ROOT, KICAD, LIBDIR, FAB, CASE, pcb_path, board_dir
import ctypes as C, sys, math, random, time, json
import numpy as np
import pcbnew
from PIL import Image, ImageDraw

LIB = C.CDLL(str(GEN / 'librouter.so'))
IP = C.POINTER(C.c_int)
UP = C.POINTER(C.c_ubyte)
DP = C.POINTER(C.c_double)
LIB.rt_init.argtypes = [C.c_int, C.c_int, C.c_double, IP, IP, UP, UP, DP, C.c_int, C.c_double]
LIB.rt_route.argtypes = [C.c_int, C.c_int, C.c_double, C.c_double, C.c_double, IP, C.c_int, IP, C.c_int, IP, C.c_int,
                         C.c_int, C.c_int, C.c_int, C.c_int, C.c_double]
LIB.rt_route.restype = C.c_int
LIB.rt_flood_net.argtypes = [C.c_int, IP, C.c_int, IP, C.c_int, UP]
LIB.rt_flood_core.argtypes = [C.c_int, IP, C.c_int, IP, C.c_int, UP, IP, IP]
LIB.rt_mark_core.argtypes = [C.c_int, IP, IP, C.c_double, IP, C.c_int, IP, C.c_double]
LIB.rt_mark.argtypes = [C.c_int, C.c_int, C.c_double, IP, C.c_int, IP, C.c_double]

MM = pcbnew.ToMM
CLASSES = ['Default', 'FLOAT', 'HV', 'PWR', 'NOCONN', 'NETZ', 'KNX', 'UX', 'LSW']
CLR = {'Default': 0.17, 'FLOAT': 0.22, 'HV': 0.86, 'PWR': 0.17, 'NOCONN': 0.17, 'NETZ': 0.86, 'KNX': 0.3, 'UX': 0.29, 'LSW': 0.36}
WID = {'Default': 0.18, 'FLOAT': 0.3, 'HV': 0.5, 'PWR': 0.3, 'NOCONN': 0.2, 'NETZ': 0.5, 'KNX': 0.25, 'LSW': 0.5}
VIA = {'Default': (0.6, 0.3), 'FLOAT': (0.8, 0.4), 'HV': (1.0, 0.5), 'PWR': (0.7, 0.35), 'NOCONN': (0.6, 0.3), 'NETZ': (1.0, 0.5), 'KNX': (0.6, 0.3), 'LSW': (1.0, 0.5)}
VIACOST = 30.0
BIAS = 0.15
PWR_NETS = {'+5V', '+3V3', 'V5_RAW', 'LDO_IN', 'VBUS', 'BCU_3V3', '+1V1'}


class Router:
    def __init__(self, board, netclass, pitch=0.05, skip=('GND',)):
        self.b = board
        self.pitch = pitch
        bb = board.GetBoardEdgesBoundingBox()
        self.x0, self.y0 = MM(bb.GetX()), MM(bb.GetY())
        self.nx = int(math.ceil(MM(bb.GetWidth()) / pitch)) + 1
        self.ny = int(math.ceil(MM(bb.GetHeight()) / pitch)) + 1
        self.netclass = dict(netclass)
        for n in PWR_NETS:
            if self.netclass.get(n, 'Default') == 'Default':
                self.netclass[n] = 'PWR'
        self.skip = set(skip)
        self.imgs = [Image.new('I', (self.nx, self.ny), 0) for _ in range(2)]
        self.cls = [Image.new('L', (self.nx, self.ny), 0) for _ in range(2)]
        self.dr = [ImageDraw.Draw(i) for i in self.imgs]
        self.dc = [ImageDraw.Draw(i) for i in self.cls]
        self.cimgs = [Image.new('I', (self.nx, self.ny), 0) for _ in range(2)]
        self.dcore = [ImageDraw.Draw(i) for i in self.cimgs]
        self.pads = []
        self.dummy = 900000
        self.thru = Image.new('L', (self.nx, self.ny), 0)
        self.dt = ImageDraw.Draw(self.thru)

    def g(self, x, y):
        return ((x - self.x0) / self.pitch, (y - self.y0) / self.pitch)

    def ncls(self, net):
        return CLASSES.index(self.netclass.get(net, 'Default'))

    def poly(self, L, pts, val, cl):
        # conservative raster: fill + outline (+1px) so copper is never under-represented
        self.dr[L].polygon(pts, fill=val, outline=val)
        self.dc[L].polygon(pts, fill=cl, outline=cl)
        if getattr(self, 'grow', 2) > 1:
            q = pts + [pts[0]]
            self.dr[L].line(q, fill=val, width=2)
            self.dc[L].line(q, fill=cl, width=2)

    def rasterize(self):
        b = self.b
        F, Bk = pcbnew.F_Cu, pcbnew.B_Cu
        for fp in b.GetFootprints():
            for p in fp.Pads():
                net = p.GetNetname()
                code = p.GetNetCode()
                if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                    c = p.GetPosition()
                    r = MM(max(p.GetDrillSize().x, p.GetDrillSize().y)) / 2 + 0.3
                    cx, cy = self.g(MM(c.x), MM(c.y))
                    rr = r / self.pitch
                    for L in (0, 1):
                        self.dr[L].ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=-1)
                    continue
                if code <= 0:
                    self.dummy += 1
                    code = self.dummy
                    cl = CLASSES.index('NOCONN')
                else:
                    cl = self.ncls(net)
                ps = p.GetEffectivePolygon()
                ol = ps.Outline(0)
                pts = [self.g(MM(ol.CPoint(i).x), MM(ol.CPoint(i).y)) for i in range(ol.PointCount())]
                layers = [L for L, lid in ((0, F), (1, Bk)) if p.IsOnLayer(lid)]
                for L in layers:
                    self.poly(L, pts, code, cl)
                    self.dcore[L].polygon(pts, fill=code)
                if len(layers) == 2:
                    self.dt.polygon(pts, fill=1)
                self.pads.append(dict(ref=fp.GetReference(), num=p.GetNumber(), net=net, code=code, layers=layers, pts=pts,
                                      c=(MM(p.GetPosition().x), MM(p.GetPosition().y))))
        for t in b.GetTracks():
            net = t.GetNetname()
            code = t.GetNetCode()
            cl = self.ncls(net)
            if t.GetClass() == 'PCB_VIA':
                c = t.GetPosition()
                cx, cy = self.g(MM(c.x), MM(c.y))
                rr = MM(t.GetWidth()) / 2 / self.pitch
                for L in (0, 1):
                    self.dcore[L].ellipse([cx - rr + 1, cy - rr + 1, cx + rr - 1, cy + rr - 1], fill=code)
                rr += 0.75
                for L in (0, 1):
                    self.dr[L].ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=code)
                    self.dc[L].ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=cl)
                self.dt.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=1)
            else:
                L = 0 if t.GetLayer() == F else 1
                a, e = t.GetStart(), t.GetEnd()
                w = MM(t.GetWidth()) / self.pitch + 1.5
                p1, p2 = self.g(MM(a.x), MM(a.y)), self.g(MM(e.x), MM(e.y))
                self.dr[L].line([p1, p2], fill=code, width=max(1, int(round(w))))
                self.dcore[L].line([p1, p2], fill=code, width=max(1, int(round(w - 3.5))))
                self.dc[L].line([p1, p2], fill=cl, width=max(1, int(round(w))))
                for p in (p1, p2):
                    r = w / 2
                    self.dr[L].ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=code)
                    self.dc[L].ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=cl)
        # keepouts
        for i in range(b.GetAreaCount()):
            z = b.GetArea(i)
            if not z.GetIsRuleArea():
                continue
            ol = z.Outline().Outline(0)
            pts = [self.g(MM(ol.CPoint(k).x), MM(ol.CPoint(k).y)) for k in range(ol.PointCount())]
            for L, lid in ((0, F), (1, Bk)):
                if z.IsOnLayer(lid):
                    self.dr[L].polygon(pts, fill=-1)
        # board edges + slots (0.3 mm edge clearance)
        for d in b.GetDrawings():
            if d.GetLayer() != pcbnew.Edge_Cuts:
                continue
            w = 0.6 / self.pitch
            if d.GetShape() == pcbnew.SHAPE_T_RECT:
                s, e = d.GetStart(), d.GetEnd()
                p1, p2 = self.g(MM(s.x), MM(s.y)), self.g(MM(e.x), MM(e.y))
                rr = 0.3 / self.pitch
                box = [min(p1[0], p2[0]) - rr, min(p1[1], p2[1]) - rr, max(p1[0], p2[0]) + rr, max(p1[1], p2[1]) + rr]
                for L in (0, 1):
                    self.dr[L].rectangle(box, fill=-1)
            else:
                s, e = d.GetStart(), d.GetEnd()
                for L in (0, 1):
                    self.dr[L].line([self.g(MM(s.x), MM(s.y)), self.g(MM(e.x), MM(e.y))], fill=-1, width=int(w))
        self.own = [np.ascontiguousarray(np.array(im, dtype=np.int32)) for im in self.imgs]
        self.ocl = [np.ascontiguousarray(np.array(im, dtype=np.uint8)) for im in self.cls]
        self.thr = np.ascontiguousarray(np.array(self.thru, dtype=np.uint8))
        self.core = [np.ascontiguousarray(np.array(im, dtype=np.int32)) for im in self.cimgs]
        # pad cell lists
        N = self.nx * self.ny
        for p in self.pads:
            cells = []
            xs = [q[0] for q in p['pts']]
            ys = [q[1] for q in p['pts']]
            x0, x1 = int(math.floor(min(xs))), int(math.ceil(max(xs)))
            y0, y1 = int(math.floor(min(ys))), int(math.ceil(max(ys)))
            im = Image.new('L', (x1 - x0 + 1, y1 - y0 + 1), 0)
            ImageDraw.Draw(im).polygon([(a - x0, b2 - y0) for a, b2 in p['pts']], fill=1)
            arr = np.array(im)
            yy, xx = np.nonzero(arr)
            # prefer inner cells (shrink) to keep the track end well inside the pad
            cx, cy = np.mean(xx), np.mean(yy)
            d = np.hypot(xx - cx, yy - cy)
            keep = d <= max(1.0, np.percentile(d, 40)) if len(d) > 4 else np.ones(len(d), bool)
            idx = ((yy[keep] + y0) * self.nx + (xx[keep] + x0))
            idx = idx[(idx >= 0) & (idx < N)]
            p['cells'] = {L: [L * N + int(i) for i in idx] for L in p['layers']}

    def init_lib(self):
        cl = (C.c_double * len(CLASSES))(*[CLR[c] for c in CLASSES])
        self._cl = cl
        rmax = max(CLR[self.netclass.get(n, 'Default')] for n in set(self.netclass)) + 0.6
        LIB.rt_init(self.nx, self.ny, self.pitch,
                    self.own[0].ctypes.data_as(IP), self.own[1].ctypes.data_as(IP),
                    self.ocl[0].ctypes.data_as(UP), self.ocl[1].ctypes.data_as(UP), cl, len(CLASSES), rmax)

    def connections(self):
        nets = {}
        for p in self.pads:
            if not p['net'] or p['net'] in self.skip or p['code'] >= 900000:
                continue
            nets.setdefault(p['net'], []).append(p)
        conns = []
        N = self.nx * self.ny
        lab = np.zeros(2 * N, dtype=np.int32)
        for net, ps in nets.items():
            n = len(ps)
            if n < 2:
                continue
            # group pads already connected by existing copper
            lab[:] = 0
            groups = []
            for i, p in enumerate(ps):
                seeds = [c for L in p['cells'] for c in p['cells'][L]]
                if not seeds:
                    continue
                if lab[seeds[0]]:
                    continue
                S = (C.c_int * len(seeds))(*seeds)
                LIB.rt_flood_core(p['code'], S, len(seeds), lab.ctypes.data_as(IP), i + 1, self.thr.ctypes.data_as(UP),
                                  self.core[0].ctypes.data_as(IP), self.core[1].ctypes.data_as(IP))
            rep = {}
            for i, p in enumerate(ps):
                seeds = [c for L in p['cells'] for c in p['cells'][L]]
                l = int(lab[seeds[0]]) if seeds else -i - 1
                rep.setdefault(l, []).append(p)
            if len(rep) < 2:
                continue
            ps = [v[0] for v in rep.values()]
            n = len(ps)
            used = {0}
            edges = []
            while len(used) < n:
                best = None
                for i in used:
                    for j in range(n):
                        if j in used:
                            continue
                        d = math.dist(ps[i]['c'], ps[j]['c'])
                        if best is None or d < best[0]:
                            best = (d, i, j)
                used.add(best[2])
                if best[0] < 1e-3:
                    continue
                edges.append((ps[best[1]], ps[best[2]], best[0]))
            for a, b2, d in edges:
                conns.append((net, a, b2, d))
        return conns

    def component(self, code, seeds):
        N = self.nx * self.ny
        if not hasattr(self, '_lab'):
            self._lab = np.zeros(2 * N, dtype=np.int32)
        lab = self._lab
        S = (C.c_int * len(seeds))(*seeds)
        n = LIB.rt_flood_core(code, S, len(seeds), lab.ctypes.data_as(IP), 1, self.thr.ctypes.data_as(UP),
                              self.core[0].ctypes.data_as(IP), self.core[1].ctypes.data_as(IP))
        idx = np.nonzero(lab)[0]
        lab[idx] = 0
        cells = list(seeds) + [int(i) for i in idx]
        if len(cells) > 30000:
            cells = list(seeds) + [int(i) for i in idx[:: max(1, len(idx) // 30000)]]
        return cells

    def route_all(self, conns, order_key=None, log=print):
        N = self.nx * self.ny
        pri = {'FLOAT': 0, 'HV': 1, 'NETZ': 1, 'PWR': 2, 'KNX': 3, 'Default': 3}
        conns = sorted(conns, key=order_key or (lambda c: (pri.get(self.netclass.get(c[0], 'Default'), 3), c[3])))
        out = (C.c_int * 400000)()
        results, failed = [], []
        t0 = time.time()
        for ci, (net, a, b2, d) in enumerate(conns):
            cls = self.netclass.get(net, 'Default')
            ncl = CLASSES.index(cls)
            code = a['code']
            ok = False
            for attempt in range(3):
                w = WID[cls] if attempt < 2 else max(0.15, WID[cls] * 0.6)
                vd = VIA[cls][0]
                margin = (8.0 if attempt == 0 else 1e4) / self.pitch
                xs = [a['c'][0], b2['c'][0]]
                ys = [a['c'][1], b2['c'][1]]
                gx0, gy0 = self.g(min(xs), min(ys))
                gx1, gy1 = self.g(max(xs), max(ys))
                bx0, by0 = max(0, int(gx0 - margin)), max(0, int(gy0 - margin))
                bx1, by1 = min(self.nx - 1, int(gx1 + margin)), min(self.ny - 1, int(gy1 + margin))
                src0 = [c for L in a['cells'] for c in a['cells'][L]]
                dst0 = [c for L in b2['cells'] for c in b2['cells'][L]]
                if not src0 or not dst0:
                    break
                src = self.component(code, src0)
                dst = self.component(code, dst0)
                if set(src0) & set(dst) or set(dst0) & set(src):
                    ok = True
                    break
                S = (C.c_int * len(src))(*src)
                D = (C.c_int * len(dst))(*dst)
                n = LIB.rt_route(code, ncl, w / 2, vd / 2, VIACOST if cls != 'HV' else 40.0, S, len(src), D, len(dst), out, 400000,
                                 bx0, by0, bx1, by1, BIAS)
                if n > 0:
                    nodes = list(out[:n])[::-1]
                    vias = [0] * n
                    for i in range(1, n):
                        if nodes[i] // N != nodes[i - 1] // N:
                            vias[i] = 1
                    NA = (C.c_int * n)(*nodes)
                    VA = (C.c_int * n)(*vias)
                    LIB.rt_mark(code, ncl, w / 2, NA, n, VA, vd / 2)
                    LIB.rt_mark_core(code, self.core[0].ctypes.data_as(IP), self.core[1].ctypes.data_as(IP), w / 2, NA, n, VA, vd / 2)
                    rr = int(vd / 2 / self.pitch)
                    flat = self.thr.reshape(-1)
                    for i in range(n):
                        if vias[i]:
                            idx = nodes[i] % N
                            x, y = idx % self.nx, idx // self.nx
                            self.thr[max(0, y - rr):y + rr + 1, max(0, x - rr):x + rr + 1] = 1
                    results.append((net, nodes, w, VIA[cls]))
                    ok = True
                    break
            if not ok:
                failed.append((net, a['ref'] + '.' + a['num'], b2['ref'] + '.' + b2['num']))
        log(f'routed {len(results)}/{len(conns)} in {time.time()-t0:.1f}s, failed {len(failed)}')
        return results, failed

    def emit(self, results):
        b = self.b
        N = self.nx * self.ny
        for net, nodes, w, (vd, vdr) in results:
            ni = b.FindNet(net)
            pts = []
            def xy(nd):
                idx = nd % N
                return (self.x0 + (idx % self.nx) * self.pitch, self.y0 + (idx // self.nx) * self.pitch)
            cur_L = nodes[0] // N
            seg = [xy(nodes[0])]
            for i in range(1, len(nodes)):
                L = nodes[i] // N
                p = xy(nodes[i])
                if L != cur_L:
                    self._flush(seg, cur_L, ni, w)
                    v = pcbnew.PCB_VIA(b)
                    v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(p[0]), pcbnew.FromMM(p[1])))
                    v.SetWidth(pcbnew.FromMM(vd))
                    v.SetDrill(pcbnew.FromMM(vdr))
                    v.SetNet(ni)
                    b.Add(v)
                    seg = [p]
                    cur_L = L
                else:
                    seg.append(p)
            self._flush(seg, cur_L, ni, w)

    def _flush(self, seg, L, ni, w):
        if len(seg) < 2:
            return
        # simplify collinear points
        simp = [seg[0]]
        for i in range(1, len(seg) - 1):
            a, b2, c = simp[-1], seg[i], seg[i + 1]
            d1 = (round((b2[0] - a[0]) / self.pitch), round((b2[1] - a[1]) / self.pitch))
            d2 = (round((c[0] - b2[0]) / self.pitch), round((c[1] - b2[1]) / self.pitch))
            g1 = math.gcd(abs(d1[0]), abs(d1[1])) or 1
            g2 = math.gcd(abs(d2[0]), abs(d2[1])) or 1
            if (d1[0] // g1, d1[1] // g1) != (d2[0] // g2, d2[1] // g2):
                simp.append(b2)
        simp.append(seg[-1])
        lid = pcbnew.F_Cu if L == 0 else pcbnew.B_Cu
        for a, b2 in zip(simp[:-1], simp[1:]):
            t = pcbnew.PCB_TRACK(self.b)
            t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]), pcbnew.FromMM(a[1])))
            t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(b2[0]), pcbnew.FromMM(b2[1])))
            t.SetWidth(pcbnew.FromMM(w))
            t.SetLayer(lid)
            t.SetNet(ni)
            self.b.Add(t)


def run(pcb_path, netclass, skip=(), pitch=0.05, out_path=None, log=print, first=(), clr=None, wid=None, grow=2):
    if clr: CLR.update(clr)
    if wid: WID.update(wid)
    b = pcbnew.LoadBoard(pcb_path)
    r = Router(b, netclass, pitch, skip)
    r.grow = grow
    r.rasterize()
    r.init_lib()
    conns = r.connections()
    log(f'{len(conns)} connections, grid {r.nx}x{r.ny}')
    pri = {'FLOAT': 0, 'HV': 1, 'NETZ': 1, 'PWR': 2, 'KNX': 3, 'Default': 3}
    key = lambda c: (first.index(c[0]) if c[0] in first else len(first), pri.get(r.netclass.get(c[0], 'Default'), 3), c[3])
    res, failed = r.route_all(conns, order_key=key, log=log)
    r.emit(res)
    b.Save(out_path or pcb_path)
    return failed


def multipass(path, netclass, first=(), passes=6, log=print, **kw):
    import shutil
    clean = path + '.clean'
    shutil.copy(path, clean)
    best = None
    order = list(first)
    for p in range(passes):
        shutil.copy(clean, path)
        failed = run(path, netclass, first=tuple(order), log=log, **kw)
        nets = []
        for f in failed:
            if f[0] not in nets:
                nets.append(f[0])
        log(f'pass {p}: {len(failed)} failed: {nets[:12]}')
        if best is None or len(failed) < best[0]:
            best = (len(failed), failed)
            shutil.copy(path, path + '.best')
        if not failed:
            break
        # promote failed nets to the front (keep previous promotions after them)
        order = nets + [n for n in order if n not in nets]
    shutil.copy(path + '.best', path)
    return best[1]


if __name__ == '__main__':
    import design
    which = sys.argv[1]
    B = design.base_board() if which == 'base' else design.front_board()
    path = pcb_path(B.name)
    kw = {}
    if which == 'front':
        kw = dict(clr={'Default': 0.15, 'PWR': 0.15, 'NOCONN': 0.15}, wid={'Default': 0.15, 'PWR': 0.2}, grow=1, skip=('GND',))
    failed = multipass(path, B.netclass, first=tuple(sys.argv[2:]), **kw)
    json.dump(failed, open(f'/tmp/failed_{which}.json', 'w'), indent=1)
    for f in failed[:40]:
        print('FAIL', f)
