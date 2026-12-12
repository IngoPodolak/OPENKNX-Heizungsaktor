from paths import GEN, ROOT, KICAD, LIBDIR, FAB, CASE, pcb_path, board_dir
import os, json, sys, uuid
import pcbnew
from design import PT, KLIB, HLIB, base_board, front_board

OUT = str(KICAD)
MM = pcbnew.FromMM


OX, OY = 30.0, 30.0


def S(a, b):
    return pcbnew.VECTOR2I(MM(a), MM(b))


def V(x, y):
    return pcbnew.VECTOR2I(MM(x + OX), MM(y + OY))


def load_fp(spec):
    lib, name = spec.split(':')
    path = HLIB if lib == 'HZA' else os.path.join(KLIB, lib + '.pretty')
    fp = pcbnew.FootprintLoad(path, name)
    assert fp is not None, spec
    return fp


def project_file(path, name, classes):
    """Write .kicad_pro with net classes + patterns (KiCad 7 format)."""
    pro = {
        "board": {"design_settings": {
            "defaults": {"board_outline_line_width": 0.1, "copper_line_width": 0.2, "copper_text_size_h": 1.5,
                         "copper_text_size_v": 1.5, "copper_text_thickness": 0.3, "silk_line_width": 0.12,
                         "silk_text_size_h": 1.0, "silk_text_size_v": 1.0, "silk_text_thickness": 0.15},
            "rules": {"min_clearance": 0.127, "min_track_width": 0.15, "min_via_diameter": 0.5, "min_through_hole_diameter": 0.2,
                      "min_hole_clearance": 0.25, "min_hole_to_hole": 0.25, "min_copper_edge_clearance": 0.3,
                      "min_silk_clearance": 0.0, "min_text_height": 0.6, "min_text_thickness": 0.1},
            "track_widths": [0.0, 0.25, 0.5, 1.0, 1.5, 2.0], "via_dimensions": [{"diameter": 0.0, "drill": 0.0},
                                                                                {"diameter": 0.6, "drill": 0.3},
                                                                                {"diameter": 1.0, "drill": 0.5}]}},
        "meta": {"filename": name + ".kicad_pro", "version": 1},
        "net_settings": {"classes": [], "meta": {"version": 3}, "netclass_patterns": []},
        "pcbnew": {"last_paths": {}}, "schematic": {}, "sheets": [], "text_variables": {}}
    defs = {
        'Default': dict(clearance=0.13, track_width=0.18, via_diameter=0.6, via_drill=0.3),
        'FLOAT': dict(clearance=0.2, track_width=0.3, via_diameter=0.8, via_drill=0.4),
        'HV': dict(clearance=0.8, track_width=0.5, via_diameter=1.0, via_drill=0.5),
        'PWR': dict(clearance=0.13, track_width=0.3, via_diameter=0.8, via_drill=0.4),
    }
    for cname, d in defs.items():
        c = {"name": cname, "bus_width": 12, "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25, "diff_pair_width": 0.2,
             "line_style": 0, "microvia_diameter": 0.3, "microvia_drill": 0.1, "pcb_color": "rgba(0, 0, 0, 0.000)",
             "schematic_color": "rgba(0, 0, 0, 0.000)", "wire_width": 6}
        c.update(d)
        pro["net_settings"]["classes"].append(c)
    for net, cl in classes.items():
        if cl != 'Default':
            pro["net_settings"]["netclass_patterns"].append({"netclass": cl, "pattern": net})
    json.dump(pro, open(path, 'w'), indent=2)


def add_line(board, layer, pts, w=0.1, closed=True):
    n = len(pts)
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(V(*pts[i]))
        s.SetEnd(V(*pts[(i + 1) % n]))
        s.SetLayer(layer)
        s.SetWidth(MM(w))
        board.Add(s)


def add_slot(board, x0, y0, x1, y1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_RECT)
    s.SetStart(V(x0, y0))
    s.SetEnd(V(x1, y1))
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(MM(0.1))
    board.Add(s)


def add_keepout(board, pts, name='keepout', layers=('F.Cu', 'B.Cu')):
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    z.SetDoNotAllowTracks(True)
    z.SetDoNotAllowVias(True)
    z.SetDoNotAllowCopperPour(True)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(False)
    ls = pcbnew.LSET()
    for l in layers:
        ls.AddLayer(board.GetLayerID(l))
    z.SetLayerSet(ls)
    ol = z.Outline()
    ol.NewOutline()
    for p in pts:
        ol.Append(MM(p[0] + OX), MM(p[1] + OY))
    z.SetZoneName(name)
    board.Add(z)
    return z


def add_zone(board, net, layer, pts, clearance=0.3, prio=0):
    z = pcbnew.ZONE(board)
    z.SetLayer(board.GetLayerID(layer))
    z.SetNet(board.FindNet(net))
    ol = z.Outline()
    ol.NewOutline()
    for p in pts:
        ol.Append(MM(p[0] + OX), MM(p[1] + OY))
    z.SetLocalClearance(MM(clearance))
    z.SetMinThickness(MM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(MM(0.4))
    z.SetThermalReliefSpokeWidth(MM(0.4))
    z.SetAssignedPriority(prio)
    board.Add(z)
    return z


def track(board, net, layer, pts, w):
    for a, b in zip(pts[:-1], pts[1:]):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(V(*a))
        t.SetEnd(V(*b))
        t.SetWidth(MM(w))
        t.SetLayer(board.GetLayerID(layer))
        t.SetNet(board.FindNet(net))
        t.SetLocked(True)
        board.Add(t)


def via(board, net, x, y, d=1.0, drill=0.5):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(V(x, y))
    v.SetWidth(MM(d))
    v.SetDrill(MM(drill))
    v.SetNet(board.FindNet(net))
    v.SetLocked(True)
    board.Add(v)


def build(B, extra):
    d = str(board_dir(B.name))
    os.makedirs(d, exist_ok=True)
    pcb_path = os.path.join(d, B.name + '.kicad_pcb')
    board = pcbnew.NewBoard(pcb_path)
    board.SetCopperLayerCount(2)
    # nets
    nets = {}
    for n in B.nets():
        ni = pcbnew.NETINFO_ITEM(board, n)
        board.Add(ni)
        nets[n] = ni
    uuids = json.load(open(os.path.join(d, 'sym_uuids.json'))) if os.path.exists(os.path.join(d, 'sym_uuids.json')) else {}
    for c in B.comps:
        p = PT[c.part]
        fp = load_fp(p['fp'])
        fp.SetReference(c.ref)
        fp.SetValue(c.val)
        fpid = pcbnew.LIB_ID(p['fp'].split(':')[0], p['fp'].split(':')[1])
        fp.SetFPID(fpid)
        if c.ref in uuids:
            fp.SetPath(pcbnew.KIID_PATH('/' + uuids[c.ref]))
        board.Add(fp)
        x, y, rot, side = c.pos
        if side == 'B':
            fp.Flip(fp.GetPosition(), False)
        fp.SetPosition(V(x, y))
        fp.SetOrientationDegrees(rot)
        for pad in fp.Pads():
            n = c.nets.get(pad.GetNumber())
            if n:
                pad.SetNet(nets[n])
        # small reference text
        r = fp.Reference()
        r.SetTextSize(S(0.6, 0.6))
        r.SetTextThickness(MM(0.1))
        fp.Value().SetVisible(False)
    # outline
    add_line(board, pcbnew.Edge_Cuts, [(0, 0), (B.w, 0), (B.w, B.h), (0, B.h)])
    legalize(board, B)
    extra(board, nets)
    project_file(os.path.join(d, B.name + '.kicad_pro'), B.name, B.netclass)
    board.Save(pcb_path)
    return pcb_path


def cy_box(fp):
    side = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
    try:
        bb = fp.GetCourtyard(side).BBox()
        if bb.GetWidth() <= 0:
            raise Exception()
    except Exception:
        bb = fp.GetBoundingBox(False, False)
    return (pcbnew.ToMM(bb.GetLeft()) - OX, pcbnew.ToMM(bb.GetTop()) - OY, pcbnew.ToMM(bb.GetRight()) - OX,
            pcbnew.ToMM(bb.GetBottom()) - OY, fp.IsFlipped())


def ov(a, b, m=0.05):
    if a[4] != b[4]:
        return False
    return not (a[2] + m <= b[0] or b[2] + m <= a[0] or a[3] + m <= b[1] or b[3] + m <= a[1])


MOVABLE_PARTS = ('R0603', 'R0402', 'C0603', 'C0402', 'C0805', 'R1206', 'B5819W', 'TP', 'CPOL', 'RN4', 'ESD2', 'ZD15')


def legalize(board, B):
    fps = {f.GetReference(): f for f in board.GetFootprints()}
    comp = {c.ref: c for c in B.comps}
    movable = [r for r, c in comp.items() if c.part in MOVABLE_PARTS and not c.group.startswith('Kanal')]
    import itertools, math
    for it in range(3):
        moved = 0
        boxes = {r: cy_box(f) for r, f in fps.items()}
        for r in movable:
            f = fps[r]
            a = boxes[r]
            if not any(ov(a, boxes[o]) for o in boxes if o != r) and a[0] >= 0.2 and a[1] >= 0.2 and a[2] <= B.w - 0.2 and a[3] <= B.h - 0.2:
                continue
            x0, y0 = comp[r].pos[0], comp[r].pos[1]
            best = None
            for rad in [0.2 * k for k in range(1, 40)]:
                for ang in range(0, 360, 15):
                    dx, dy = rad * math.cos(math.radians(ang)), rad * math.sin(math.radians(ang))
                    w, h = a[2] - a[0], a[3] - a[1]
                    cx, cy = (a[0] + a[2]) / 2 + dx, (a[1] + a[3]) / 2 + dy
                    nb = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, a[4])
                    if nb[0] < 0.2 or nb[1] < 0.2 or nb[2] > B.w - 0.2 or nb[3] > B.h - 0.2:
                        continue
                    if any(ov(nb, boxes[o]) for o in boxes if o != r):
                        continue
                    best = (dx, dy, nb)
                    break
                if best:
                    break
            if best:
                dx, dy, nb = best
                f.SetPosition(V(x0 + dx, y0 + dy))
                comp[r].pos = (x0 + dx, y0 + dy) + tuple(comp[r].pos[2:])
                boxes[r] = nb
                moved += 1
        if not moved:
            break


# ------------------------------------------------------------------ base extras
def base_extra(board, nets):
    W, H = 101.0, 86.0
    cs = [21.0 + 6.6 * i for i in range(12)]
    # isolation slots under reinforced-isolation parts (SELV <-> mains)
    for c in cs:
        add_slot(board, c - 1.4, 54.1, c + 1.4, 55.1)
    add_slot(board, 8.0, 54.1, 16.0, 55.1)        # ACS724
    add_slot(board, 1.4, 54.1, 4.6, 55.1)         # LTV-814S
    add_slot(board, 43.4, 70.5, 44.6, 85.0)       # HLK-2M05 between AC and DC pins
    # barrier keepouts (no copper between SELV and mains)
    add_keepout(board, [(0, 51.3), (W, 51.3), (W, 58.2), (0, 58.2)], 'Barriere Netz/SELV')
    add_keepout(board, [(0, 66.6), (43.3, 66.6), (43.3, 86), (37.6, 86), (37.6, 72.9), (0, 72.9)], 'Barriere Netzteil')
    # channel separation strips (functional insulation between channels)
    for c in cs[:-1]:
        x = c + 3.3
        add_keepout(board, [(x - 0.25, 17.0), (x + 0.25, 17.0), (x + 0.25, 48.4), (x - 0.25, 48.4)], 'Kanaltrennung')
    # pre-routed buses (locked)
    npins = [8.75] + [13.75 + 7 * k + 3.5 for k in range(6)] + [57.25 + 7 * k + 3.5 for k in range(6)]
    track(board, 'NX', 'B.Cu', [(npins[0], 3.0), (npins[-1], 3.0)], 1.5)
    for x in npins:
        track(board, 'NX', 'B.Cu', [(x, 3.0), (x, 6.0)], 1.2)
    track(board, 'UX_F', 'B.Cu', [(9.0, 15.0), (cs[-1] + 2.0, 15.0)], 2.0)
    # NX trunk along left edge (bottom) down to the supply-sense opto
    track(board, 'NX', 'B.Cu', [(npins[0], 3.0), (2.0, 3.0), (2.0, 47.6)], 1.0)
    via(board, 'NX', 2.0, 47.6)
    track(board, 'NX', 'F.Cu', [(2.0, 47.6), (1.73, 48.4), (1.73, 49.85)], 0.6)
    # OUT_k: terminal A_k (lower pin) -> bridge AC pin 4
    xa = [13.75 + 7 * k for k in range(6)] + [57.25 + 7 * k for k in range(6)]
    for k, (x_a, c) in enumerate(zip(xa, cs)):
        n = f'OUT{k+1}'
        track(board, n, 'F.Cu', [(x_a, 11.0), (x_a, 13.4), (c - 2.0, 13.4), (c - 2.0, 17.775)], 0.6)
    for c in cs:
        via(board, 'UX_F', c + 2.0, 16.25)
        track(board, 'UX_F', 'B.Cu', [(c + 2.0, 15.0), (c + 2.0, 16.25)], 1.0)
        track(board, 'UX_F', 'F.Cu', [(c + 2.0, 16.25), (c + 2.0, 17.775)], 0.8)
    for i, c in enumerate(cs):
        if i % 2 == 1:   # type B: DCP from bridge(+) down to MOSFET tab via bottom layer
            n = f'DCP{i+1}'
            track(board, n, 'F.Cu', [(c - 2.0, 23.73), (c - 2.0, 25.0)], 0.6)
            via(board, n, c - 2.0, 25.0)
            track(board, n, 'B.Cu', [(c - 2.0, 25.0), (c - 2.0, 45.6), (c, 47.6)], 0.6)
            via(board, n, c, 47.6)
            track(board, n, 'F.Cu', [(c, 47.6), (c, 45.6)], 0.8)
    # UX_FU: fuse F1 -> ACS724 IP+ (bottom along x=6.5, then top)
    track(board, 'UX_FU', 'B.Cu', [(4.6, 24.78), (6.5, 26.68), (6.5, 44.6)], 1.0)
    via(board, 'UX_FU', 6.5, 44.6)
    track(board, 'UX_FU', 'F.Cu', [(6.5, 44.6), (12.0, 44.6), (14.5, 47.1), (14.5, 48.6)], 1.0)
    track(board, 'UX_FU', 'F.Cu', [(12.635, 48.6), (16.445, 48.6)], 1.0)
    for x in (12.635, 13.905, 15.175, 16.445):
        track(board, 'UX_FU', 'F.Cu', [(x, 48.6), (x, 49.6)], 0.6)
    track(board, 'UX_F', 'B.Cu', [(9.0, 15.0), (9.0, 46.9)], 1.5)
    track(board, 'UX_F', 'F.Cu', [(3.3375, 31.0), (9.0, 31.0)], 0.6)
    for k, c in enumerate(cs):
        track(board, f'LEDK{k+1}', 'F.Cu', [(c + 1.27, 59.35), (c + 1.27, 61.075)], 0.3)
    via(board, 'UX_F', 9.0, 31.0)
    via(board, 'UX_F', 9.0, 46.9)
    track(board, 'UX_F', 'F.Cu', [(9.0, 46.9), (9.0, 48.6)], 1.0)
    track(board, 'UX_F', 'F.Cu', [(7.555, 48.6), (11.365, 48.6)], 1.0)
    for x in (7.555, 8.825, 10.095, 11.365):
        track(board, 'UX_F', 'F.Cu', [(x, 48.6), (x, 49.6)], 0.6)
    # GND pour on SELV island (both layers)
    isl = [(0.3, 58.6), (100.7, 58.6), (100.7, 85.7), (44.4, 85.7), (44.4, 66.4), (0.3, 66.4)]
    add_zone(board, 'GND', 'B.Cu', isl, 0.3)
    add_zone(board, 'GND', 'F.Cu', isl, 0.3)
    # silkscreen texts
    def txt(s, x, y, size=1.0, layer=pcbnew.F_SilkS):
        t = pcbnew.PCB_TEXT(board)
        t.SetText(s)
        t.SetPosition(V(x, y))
        t.SetTextSize(S(size, size))
        t.SetTextThickness(MM(size * 0.15))
        t.SetLayer(layer)
        board.Add(t)
    txt('HZA-12 Basis v1.0', 80.0, 84.5, 1.2)
    txt('ACHTUNG 230V', 22.0, 70.0, 1.2)
    txt('SELV', 30.0, 64.5, 1.0)
    for k, c in enumerate(cs):
        txt(f'{k+1}', c, 50.9, 0.8)


def front_extra(board, nets):
    W, H = 101.0, 43.0
    add_zone(board, 'GND', 'B.Cu', [(0.3, 0.3), (W - 0.3, 0.3), (W - 0.3, H - 0.3), (0.3, H - 0.3)], 0.25)
    add_zone(board, 'GND', 'F.Cu', [(0.3, 0.3), (W - 0.3, 0.3), (W - 0.3, H - 0.3), (0.3, H - 0.3)], 0.25)
    import design as _d
    for x in _d.LED_X:   # GND-Durchkontaktierung je WS2812 (Pads sonst eingeschlossen)
        for gx in (x - 0.585, x + 2.415):
            track(board, 'GND', 'F.Cu', [(gx, 22.05), (gx, 21.25)], 0.3)
            via(board, 'GND', gx, 21.25, 0.6, 0.3)
        track(board, 'GND', 'F.Cu', [(x + 0.48, 20.4), (x + 0.48, 19.5)], 0.3)
        track(board, 'GND', 'F.Cu', [(x - 2.075, 29.575), (x - 2.075, 30.75)], 0.3)
        via(board, 'GND', x - 2.075, 30.75, 0.6, 0.3)
        via(board, 'GND', x + 0.48, 19.5, 0.6, 0.3)
    track(board, 'GND', 'F.Cu', [(59.075, 14.86), (59.725, 14.86)], 0.25)
    track(board, 'GND', 'F.Cu', [(59.4, 14.86), (59.4, 16.3)], 0.25)
    via(board, 'GND', 59.4, 16.3, 0.6, 0.3)
    for yy in (16.65, 18.55):
        track(board, 'GND', 'F.Cu', [(23.26, yy), (22.1, yy)], 0.3)
        via(board, 'GND', 22.1, yy, 0.6, 0.3)
    track(board, 'GND', 'F.Cu', [(65.575, 14.86), (65.575, 16.25)], 0.3)
    via(board, 'GND', 65.575, 16.25, 0.6, 0.3)
    for dx in (-0.8, 0.8):          # Wärme-/GND-Vias im Exposed Pad des RP2040
        for dy in (-0.8, 0.8):
            via(board, 'GND', 75.0 + dx, 10.5 + dy, 0.6, 0.3)

    def txt(s, x, y, size=1.0, layer=pcbnew.F_SilkS):
        t = pcbnew.PCB_TEXT(board)
        t.SetText(s)
        t.SetPosition(V(x, y))
        t.SetTextSize(S(size, size))
        t.SetTextThickness(MM(size * 0.15))
        t.SetLayer(layer)
        board.Add(t)
    from design import LED_X
    for k, x in enumerate(LED_X):
        txt(str(k + 1), x, 32.2, 1.0)
    txt('HZA-12 Front v1.1', 86.0, 41.0, 1.0)


if __name__ == '__main__':
    print(build(base_board(), base_extra))
    print(build(front_board(), front_extra))
