"""PathFinder (negotiated congestion) driver – used for the logic/front board."""
from paths import GEN, ROOT, KICAD, LIBDIR, FAB, CASE, pcb_path, board_dir
import ctypes as C, math, sys, time, json
import numpy as np
import pcbnew
from PIL import Image, ImageDraw
import autoroute as AR

L = C.CDLL(str(GEN / 'libpf.so'))
IP, SP, FP = C.POINTER(C.c_int), C.POINTER(C.c_short), C.POINTER(C.c_float)
L.pf_init.argtypes = [C.c_int, C.c_int, C.c_double, IP, IP, SP, SP, FP, FP]
L.pf_route.argtypes = [C.c_int, C.c_double, C.c_double, C.c_double, C.c_float, C.c_float, IP, C.c_int, IP, C.c_int, IP, C.c_int,
                       C.c_int, C.c_int, C.c_int, C.c_int, C.c_float]
L.pf_route.restype = C.c_int
L.pf_use.argtypes = [IP, C.c_int, IP, C.c_double, C.c_double, C.c_int]
L.pf_conflicts.argtypes = [IP, C.c_int, IP, C.c_double, C.c_double, C.c_float]
L.pf_conflicts.restype = C.c_int
MM = pcbnew.ToMM


def route(pcb_path, netclass, clr=0.15, wid=None, via=(0.6, 0.3), pitch=0.05, skip=('GND',), iters=40, log=print):
    wid = wid or {}
    b = pcbnew.LoadBoard(pcb_path)
    R = AR.Router(b, netclass, pitch, skip)
    R.grow = 1
    R.rasterize()            # gives pads (cells, polygons) and conservative owner raster
    nx, ny, N = R.nx, R.ny, R.nx * R.ny
    # static raster: dilate copper by clr/2 (conservative), then cores
    img = [Image.new('I', (nx, ny), 0) for _ in range(2)]
    dr = [ImageDraw.Draw(i) for i in img]
    dil = int(math.floor(clr / 2 / pitch + 1e-6)) if pitch >= 0.05 else int(math.ceil(clr / 2 / pitch - 1e-6))
    # static copper at true size: pads from core raster + existing tracks/vias at nominal width
    own = [R.core[0].copy(), R.core[1].copy()]
    for Lr in range(2):
        im = Image.fromarray(own[Lr].astype(np.int32), mode='I')
        d = ImageDraw.Draw(im)
        for t in b.GetTracks():
            code = t.GetNetCode()
            if t.GetClass() == 'PCB_VIA':
                c = t.GetPosition(); cx, cy = R.g(MM(c.x), MM(c.y)); rr = MM(t.GetWidth()) / 2 / pitch
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=code)
            elif (t.GetLayer() == pcbnew.F_Cu) == (Lr == 0):
                p1 = R.g(MM(t.GetStart().x), MM(t.GetStart().y)); p2 = R.g(MM(t.GetEnd().x), MM(t.GetEnd().y))
                ww = MM(t.GetWidth()) / pitch
                d.line([p1, p2], fill=code, width=max(1, int(round(ww))))
                for p in (p1, p2):
                    d.ellipse([p[0] - ww / 2, p[1] - ww / 2, p[0] + ww / 2, p[1] + ww / 2], fill=code)
        arr = np.array(im, dtype=np.int32)
        arr[R.own[Lr] == -1] = -1          # keepouts / edges / NPTH
        own[Lr] = arr
    # start from conservative owner raster, dilate each foreign-owned cell by 'dil' using max filter per net id
    st = []
    for Lr in range(2):
        a = own[Lr].copy()
        res = a.copy()
        # dilation: for each offset within radius, copy non-zero owners where res==0
        offs = [(dx, dy) for dy in range(-dil, dil + 1) for dx in range(-dil, dil + 1) if dx * dx + dy * dy <= dil * dil]
        for dx, dy in offs:
            sh = np.zeros_like(a)
            ys0, ys1 = max(0, dy), ny + min(0, dy)
            xs0, xs1 = max(0, dx), nx + min(0, dx)
            sh[ys0:ys1, xs0:xs1] = a[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
            m = (res == 0) & (sh != 0)
            res[m] = sh[m]
            conflict = (res != 0) & (sh != 0) & (res != sh) & (a == 0)
            res[conflict & (res > 0) & (sh > 0)] = -1   # zone between two different nets: unusable
        res[a != 0] = a[a != 0]
        st.append(np.ascontiguousarray(res.astype(np.int32)))
    use = [np.zeros(N, dtype=np.int16) for _ in range(2)]
    hist = [np.zeros(N, dtype=np.float32) for _ in range(2)]
    L.pf_init(nx, ny, pitch, st[0].ctypes.data_as(IP), st[1].ctypes.data_as(IP), use[0].ctypes.data_as(SP), use[1].ctypes.data_as(SP),
              hist[0].ctypes.data_as(FP), hist[1].ctypes.data_as(FP))
    # nets & MST (connectivity-aware via AR.connections grouping)
    R.init_lib()
    conns = R.connections()
    nets = {}
    for net, a, b2, d in conns:
        nets.setdefault(net, []).append((a, b2))
    order = sorted(nets, key=lambda n: sum(math.dist(a['c'], b2['c']) for a, b2 in nets[n]))
    paths = {n: [] for n in nets}           # list of (nodes, vias, w)
    out = (C.c_int * 400000)()
    pfac = 0.5
    todo = list(order)
    t0 = time.time()
    best = None
    for it in range(iters):
        failed = []
        for net in todo:
            w = wid.get(R.netclass.get(net, 'Default'), 0.15)
            rf = w / 2 + clr / 2
            vrf = via[0] / 2 + clr / 2
            # rip up
            if paths[net]:
                nodes = [x for p in paths[net] for x in p[0]]
                vias = [x for p in paths[net] for x in p[1]]
                L.pf_use((C.c_int * len(nodes))(*nodes), len(nodes), (C.c_int * len(vias))(*vias), rf, vrf, -1)
            paths[net] = []
            tree = set()
            code = nets[net][0][0]['code']
            for a, b2 in nets[net]:
                src = [c for Lr in a['cells'] for c in a['cells'][Lr]] + list(tree)
                dst = [c for Lr in b2['cells'] for c in b2['cells'][Lr]]
                if set(dst) & set(src):
                    continue
                xs = [a['c'][0], b2['c'][0]]
                ys = [a['c'][1], b2['c'][1]]
                m = 10.0 / pitch
                gx0, gy0 = R.g(min(xs), min(ys))
                gx1, gy1 = R.g(max(xs), max(ys))
                bx0, by0 = max(0, int(gx0 - m)), max(0, int(gy0 - m))
                bx1, by1 = min(nx - 1, int(gx1 + m)), min(ny - 1, int(gy1 + m))
                S = (C.c_int * len(src))(*src)
                D = (C.c_int * len(dst))(*dst)
                n = L.pf_route(code, w / 2, rf, vrf, 8.0, pfac, S, len(src), D, len(dst), out, 400000, bx0, by0, bx1, by1, 0.2)
                if n <= 0:
                    n = L.pf_route(code, w / 2, rf, vrf, 8.0, pfac, S, len(src), D, len(dst), out, 400000, 0, 0, nx - 1, ny - 1, 0.2)
                if n <= 0:
                    failed.append((net, a['ref'] + '.' + a['num'], b2['ref'] + '.' + b2['num']))
                    continue
                nodes = list(out[:n])[::-1]
                vias = [0] + [1 if nodes[i] // N != nodes[i - 1] // N else 0 for i in range(1, n)]
                paths[net].append((nodes, vias, w))
                tree.update(nodes)
                tree.update([c for Lr in b2['cells'] for c in b2['cells'][Lr]])
            nodes = [x for p in paths[net] for x in p[0]]
            vias = [x for p in paths[net] for x in p[1]]
            if nodes:
                L.pf_use((C.c_int * len(nodes))(*nodes), len(nodes), (C.c_int * len(vias))(*vias), rf, vrf, 1)
        # conflicts
        conf = {}
        for net in nets:
            if not paths[net]:
                continue
            w = wid.get(R.netclass.get(net, 'Default'), 0.15)
            nodes = [x for p in paths[net] for x in p[0]]
            vias = [x for p in paths[net] for x in p[1]]
            c = L.pf_conflicts((C.c_int * len(nodes))(*nodes), len(nodes), (C.c_int * len(vias))(*vias),
                               w / 2 + clr / 2, via[0] / 2 + clr / 2, 1.0)
            if c:
                conf[net] = c
        nf = len(failed)
        log(f'iter {it}: conflicts in {len(conf)} nets, unrouted {nf}, pfac {pfac:.2f}, t={time.time()-t0:.0f}s')
        score = len(conf) * 10 + nf * 100
        if best is None or score < best[0]:
            best = (score, {n: list(p) for n, p in paths.items()}, list(failed), dict(conf))
        if not conf and not failed:
            break
        todo = [n for n in order if n in conf or any(f[0] == n for f in failed)]
        pfac = min(pfac * 1.3, 60.0)
    score, paths, failed, conf = best
    # emit only conflict-free nets fully; conflicting nets too (DRC will flag) – keep best
    res = []
    for net, ps in paths.items():
        for nodes, vias, w in ps:
            res.append((net, nodes, w, via))
    R.emit(res)
    b.Save(pcb_path)
    return failed, conf


if __name__ == '__main__':
    import design
    B = design.front_board()
    path = pcb_path(B.name)
    f, c = route(path, B.netclass, clr=0.15, wid={'Default': 0.15, 'PWR': 0.15}, iters=int(sys.argv[1]) if len(sys.argv) > 1 else 30,
                 pitch=float(sys.argv[2]) if len(sys.argv) > 2 else 0.05)
    json.dump({'failed': f, 'conflicts': c}, open('/tmp/pf_front.json', 'w'), indent=1)
    print('failed', f)
    print('conflicts', c)
