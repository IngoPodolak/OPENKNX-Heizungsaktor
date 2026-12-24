from paths import GEN, ROOT, KICAD, LIBDIR, FAB, CASE, pcb_path, board_dir
import os, json, sys, uuid
import pcbnew
import design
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
        'HV': dict(clearance=1.5, track_width=0.8, via_diameter=1.0, via_drill=0.5),
        'UX': dict(clearance=0.25, track_width=0.6, via_diameter=1.0, via_drill=0.5),
        'NETZ': dict(clearance=0.8, track_width=0.5, via_diameter=1.0, via_drill=0.5),
        'KNX': dict(clearance=0.13, track_width=0.18, via_diameter=0.6, via_drill=0.3),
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


def add_keepout(board, pts, name='keepout', layers=('F.Cu', 'B.Cu'), tracks=True):
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    z.SetDoNotAllowTracks(tracks)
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
    movable = [r for r, c in comp.items() if c.part in MOVABLE_PARTS and not c.group.startswith('Kanal')
               and c.group not in ('KNX-Insel', 'Strommessung')]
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
def base_tracks(board):
    """Fest verlegt (gesperrt): alle Leitungen mit Laststrom, die Zündleitungen bis zu den Gate-Widerständen
    und die Messabgriffe am Messwiderstand. Der Autorouter verlegt die Logik und die KNX-Insel.
    v3.0: Ux-Eingang, Sicherung, Varistor und Messwiderstand rechts, KNX-Insel mit X1 links."""
    T = lambda net, layer, pts, w: track(board, net, layer, pts, w)
    F, B = 'F.Cu', 'B.Cu'
    xs = design.OUT_X
    XR = 99.7                                                           # Nx-Schiene am rechten Rand
    # ---------- Nx: Sammelschiene oben (Unterseite), Zuleitung am rechten Rand (Unterseite)
    T('NX', B, [(xs[0] + 3.5, 2.6), (XR - 0.9, 2.6)], 1.6)
    for x in xs:
        T('NX', B, [(x + 3.5, 2.6), (x + 3.5, 6.0)], 1.2)
        T('NX', B, [(x + 3.5, 6.0), (x + 3.5, 11.0)], 1.0)
    T('NX', B, [(XR - 0.9, 2.6), (XR, 3.5), (XR, 71.1), (85.25, 71.1)], 1.2)
    T('NX', B, [(85.25, 71.1), (85.25, 80.0)], 1.0)
    T('NX', B, [(88.75, 71.1), (88.75, 80.0)], 1.0)
    T('NX', B, [(XR, 55.0), (98.0, 55.0)], 1.0)                        # Varistor RV1
    # ---------- Ux: Klemme -> Sicherung F1 -> Varistor -> Messwiderstand R3 (alles Oberseite)
    T('UX_IN', F, [(95.75, 80.0), (95.75, 75.0), (92.25, 75.0), (92.25, 80.0)], 1.0)
    T('UX_IN', F, [(94.0, 75.0), (94.0, 64.54)], 1.5)
    T('UX_FU', F, [(94.0, 59.46), (94.0, 57.0), (94.46, 56.5), (94.46, 49.3)], 1.5)   # R3 Pin 1 (rechts)
    T('UX_FU', F, [(94.46, 53.37), (90.5, 53.37)], 1.0)                                # Varistor RV1 Pin 2
    # ---------- R3 Pin 2 (links) -> Vias -> Ux-Schiene aller Triacs (T1), Unterseite
    T('UX_F', F, [(88.8, 48.6), (88.8, 46.4), (89.9, 45.3), (92.4, 45.3)], 1.0)
    for x in (90.0, 91.2, 92.4):
        via(board, 'UX_F', x, 45.3, 1.0, 0.5)
        T('UX_F', B, [(x, 45.3), (x, 40.6)], 1.0)
    X0 = 16.0                                                          # linkes Ende: 8 mm Abstand zur KNX-Insel (X1)
    T('UX_F', B, [(X0, 40.6), (92.4, 40.6)], 2.0)
    T('UX_F', F, [(87.5, 47.0), (88.2, 47.8)], 0.4)                    # zur Netzbrücke NT1 (+5 V der Logik)
    # Messabgriffe an den Innenkanten des Messwiderstands (Vierleitermessung), UX_FU über die Unterseite
    T('UX_F', F, [(89.2, 50.6), (89.2, 52.2), (86.83, 52.2)], 0.25)
    T('UX_F', F, [(88.0, 52.2), (88.0, 53.7), (86.83, 53.7)], 0.25)
    T('UX_FU', F, [(93.75, 50.9), (92.6, 52.0)], 0.25)
    via(board, 'UX_FU', 92.6, 52.0, 0.6, 0.3)
    T('UX_FU', B, [(92.6, 52.0), (92.6, 56.0), (88.6, 56.0)], 0.25)
    via(board, 'UX_FU', 88.6, 56.0, 0.6, 0.3)
    T('UX_FU', F, [(88.6, 56.0), (88.6, 55.2), (86.83, 55.2)], 0.25)
    T('UX_FU', F, [(88.6, 56.0), (88.6, 56.7), (86.83, 56.7)], 0.25)
    # ---------- je Kanal: Abgang -> Kühlfahne (T2), T1 -> Schiene, Gate -> 1 kOhm nach T1 und 120 Ohm zum TLC5925
    for i, x in enumerate(xs):
        k = i + 1
        yo = design.TRIAC_Y[i % 2]
        yp = yo + 5.04                                                 # Anschlussbeine
        T(f'OUT{k}', F, [(x, 6.0), (x, 11.0), (x, yo - 3.6)], 1.2)
        T('UX_F', F, [(x - 2.28, yp), (x - 2.28, yp + 1.6)], 0.8)
        via(board, 'UX_F', x - 2.28, yp + 1.6, 1.0, 0.5)
        if x - 2.28 < X0:              # Kanal 1: im Bogen an der KNX-Insel vorbei zur Schiene
            T('UX_F', B, [(x - 2.28, yp + 1.6), (x - 2.28, 33.0), (X0, 37.5), (X0, 40.6)], 0.8)
        else:
            T('UX_F', B, [(x - 2.28, yp + 1.6), (x - 2.28, 40.6)], 0.8)
        T('UX_F', F, [(x - 2.28, yp + 0.86), (x - 0.83, yp + 0.86)], 0.4)
        T(f'G{k}', F, [(x + 0.83, yp + 0.86), (x + 2.28, yp + 0.86)], 0.3)
        T(f'G{k}', F, [(x + 2.28, yp), (x + 2.28, 44.17)], 0.25)


# Lage der KNX-Insel (v3.0): senkrechter Streifen mit X1 am linken Rand + Block unten links (1-Wire, KNX, Isolator)
ISL_STRIP = (0.3, 46.0, 7.0, 86.0)
ISL_BLOCK = (0.3, 70.0, 27.9, 86.0)


def base_extra(board, nets):
    """Grundplatine v3.0 (Triac): Schlitze, Sperrflächen (Netzteil-Eingang und KNX-Insel), feste Leitungen."""
    W, H = 101.0, 86.0
    # --- Frässchlitze
    add_slot(board, 30.5, 73.9, 32.5, 85.3)                     # ISO7762F (KNX-Insel <-> Basis auf Ux-Potential)
    add_slot(board, 49.3, 69.2, 50.5, 79.6)                     # Netzteil: Netz <-> Ausgang
    # --- Netzteil-Eingang L/N: 6 mm zu allem anderen (DRC-Regel), hier zusätzlich als Sperrflächen für Leiterbahnen
    add_keepout(board, [(46.0, 64.0), (86.4, 64.0), (86.4, 69.4), (46.0, 69.4)], 'Barriere Netz oben')
    add_keepout(board, [(46.0, 69.4), (52.0, 69.4), (52.0, H), (46.0, H)], 'Barriere Netz links')
    add_keepout(board, [(80.3, 69.4), (86.3, 69.4), (86.3, H), (80.3, H)], 'Barriere Netz rechts')
    add_keepout(board, [(52.0, 69.4), (80.3, 69.4), (80.3, H), (52.0, H)], 'Netz nur oben', layers=('B.Cu',))
    add_keepout(board, [(0, 85.45), (W, 85.45), (W, H), (0, H)], 'Rand unten')
    add_keepout(board, [(0, 0), (0.55, 0), (0.55, H), (0, H)], 'Rand links')
    # --- KNX-Insel: verstärkte Trennung, 8 mm zu allem anderen (DRC-Regel) + Sperrring für Leiterbahnen
    sx0, sy0, sx1, _ = ISL_STRIP
    bx0, by0, bx1, _ = ISL_BLOCK
    add_keepout(board, [(0.0, sy0 - 8.0), (sx1 + 8.0, sy0 - 8.0), (sx1 + 8.0, by0 - 8.0), (bx1 + 8.0, by0 - 8.0),
                        (bx1 + 8.0, 85.45), (bx1, 85.45), (bx1, by0), (sx1, by0), (sx1, sy0), (0.0, sy0)],
                'Trennung KNX-Insel')
    base_tracks(board)
    # --- Masseflächen: Basis-Logik (GND = Ux - 5 V) und KNX-Insel (GNDK); Abstände setzen die DRC-Regeln durch
    logik = [(16.0, 43.4), (86.3, 43.4), (86.3, 85.7), (36.0, 85.7), (36.0, 62.0), (16.0, 62.0)]
    add_zone(board, 'GND', 'B.Cu', logik, 0.3)
    add_zone(board, 'GND', 'F.Cu', logik, 0.3)
    knx = [(sx0, sy0), (sx1, sy0), (sx1, by0), (bx1 - 0.9, by0), (bx1 - 0.9, 85.7), (sx0, 85.7)]   # Fläche endet vor den Isolator-Pads
    add_zone(board, 'GNDK', 'B.Cu', knx, 0.3)
    add_zone(board, 'GNDK', 'F.Cu', knx, 0.3)

    def txt(s, x, y, size=1.0, layer=pcbnew.F_SilkS):
        t = pcbnew.PCB_TEXT(board)
        t.SetText(s)
        t.SetPosition(V(x, y))
        t.SetTextSize(S(size, size))
        t.SetTextThickness(MM(size * 0.15))
        t.SetLayer(layer)
        board.Add(t)
    txt('HZA-12 Basis v3.1', 52.0, 59.2, 1.2)
    txt('ACHTUNG: ganze Platine auf Ux-Potential', 56.0, 61.0, 0.9)
    txt('KNX/SELV', 14.0, 72.4, 0.8)
    for k, x in enumerate(design.OUT_X):
        txt(f'{k+1}', x + 3.6, design.TRIAC_Y[k % 2] - 2.0, 0.8)
    for x, s_ in ((87.6, 'Ux'), (91.1, 'Ux'), (94.6, 'Nx'), (98.1, 'Nx'), (69.15, 'L'), (72.65, 'L'), (76.15, 'N'), (79.65, 'N')):
        txt(s_, x, 71.8 if x < 82 else 73.2, 0.8)


def front_extra(board, nets):
    W, H = 101.0, 43.0
    add_zone(board, 'GND', 'B.Cu', [(0.3, 0.3), (W - 0.3, 0.3), (W - 0.3, H - 0.3), (0.3, H - 0.3)], 0.25)
    add_zone(board, 'GND', 'F.Cu', [(0.3, 0.3), (W - 0.3, 0.3), (W - 0.3, H - 0.3), (0.3, H - 0.3)], 0.25)
    for (hx, hy, r) in ((3.0, 33.2, 0.9), (10.5, 33.2, 1.1)):   # Haltestifte USB-C (NPTH) freihalten
        add_keepout(board, [(hx - r, hy - r), (hx + r, hy - r), (hx + r, hy + r), (hx - r, hy + r)], 'USB-Stift')
    for dx in (-0.8, 0.8):          # GND-Vias im Exposed Pad des RP2040
        for dy in (-0.8, 0.8):
            via(board, 'GND', 27.0 + dx, 8.0 + dy, 0.6, 0.3)

    def txt(s, x, y, size=1.0, layer=pcbnew.F_SilkS):
        t = pcbnew.PCB_TEXT(board)
        t.SetText(s)
        t.SetPosition(V(x, y))
        t.SetTextSize(S(size, size))
        t.SetTextThickness(MM(size * 0.15))
        t.SetLayer(layer)
        board.Add(t)
    from design import LED_X, X_DEV
    for k, x in enumerate(LED_X):
        txt(str(k + 1), x, 14.9, 1.0)
    txt('NETZ', X_DEV, 9.0, 0.8)
    txt('HAND', X_DEV, 14.9, 0.8)
    txt('PROG', 6.75, 14.9, 0.8)
    txt('OpenKNX HZA-12 Front v1.1', 80.0, 41.6, 0.9)


if __name__ == '__main__':
    import sys
    which = sys.argv[1] if len(sys.argv) > 1 else 'beide'   # base | front | beide  (ACHTUNG: überschreibt das Layout)
    if which in ('base', 'beide'):
        print(build(base_board(), base_extra))
    if which in ('front', 'beide'):
        print(build(front_board(), front_extra))
