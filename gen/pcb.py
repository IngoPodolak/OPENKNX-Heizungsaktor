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
        'KNX': dict(clearance=0.15, track_width=0.25, via_diameter=0.6, via_drill=0.3),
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
    """Fest verlegt (gesperrt): alle Leitungen mit Laststrom, die Zündleitungen bis zu den Gate-Widerständen,
    die Messabgriffe am Messwiderstand und die KNX-Insel. Der Autorouter verlegt nur die Logik."""
    T = lambda net, layer, pts, w: track(board, net, layer, pts, w)
    F, B = 'F.Cu', 'B.Cu'
    xs = design.OUT_X
    # ---------- Nx: Sammelschiene oben (Unterseite), Zuleitung am linken Rand (Unterseite)
    T('NX', B, [(2.2, 2.6), (xs[-1] + 3.5, 2.6)], 1.6)
    for x in xs:
        T('NX', B, [(x + 3.5, 2.6), (x + 3.5, 6.0)], 1.2)
        T('NX', B, [(x + 3.5, 6.0), (x + 3.5, 11.0)], 1.0)
    T('NX', B, [(2.2, 2.6), (1.3, 3.5), (1.3, 71.1), (15.75, 71.1)], 1.2)
    T('NX', B, [(15.75, 71.1), (15.75, 80.0)], 1.0)
    T('NX', B, [(12.25, 71.1), (12.25, 80.0)], 1.0)
    T('NX', B, [(1.3, 52.0), (3.0, 52.0)], 1.0)                       # Varistor RV1
    # ---------- Ux: Klemme -> Sicherung F1 -> Varistor -> Messwiderstand R3 (alles Oberseite)
    T('UX_IN', F, [(5.25, 80.0), (5.25, 75.0), (8.75, 75.0), (8.75, 80.0)], 1.0)
    T('UX_IN', F, [(7.0, 75.0), (7.0, 64.54)], 1.5)
    T('UX_FU', F, [(7.01, 59.46), (7.01, 57.1), (10.5, 53.63), (10.5, 48.46)], 1.5)
    # ---------- Ux hinter dem Messwiderstand = gemeinsame Schiene aller Triacs (T1), Unterseite
    for x in (9.3, 10.5, 11.7):
        via(board, 'UX_F', x, 40.9, 1.0, 0.5)
        T('UX_F', F, [(x, 42.4), (x, 40.9)], 1.0)
    T('UX_F', B, [(9.3, 40.6), (xs[-1] - 2.28, 40.6)], 2.0)
    T('UX_F', F, [(11.9, 42.9), (12.6, 43.4), (13.1, 43.4)], 0.4)      # zur Netzbrücke NT1 (+5 V der Logik)
    # Messabgriffe direkt an den Innenkanten des Messwiderstands (Vierleitermessung)
    T('UX_F', F, [(12.0, 43.0), (12.0, 44.4), (13.17, 44.4)], 0.25)
    T('UX_F', F, [(12.5, 44.4), (12.5, 45.95), (13.17, 45.95)], 0.25)
    T('UX_FU', F, [(11.8, 48.3), (12.5, 48.3)], 0.25)
    T('UX_FU', F, [(13.17, 47.6), (12.5, 47.6), (12.5, 49.15), (13.17, 49.15)], 0.25)
    # ---------- je Kanal: Abgang -> Kühlfahne (T2), T1 -> Schiene, Gate -> 1 kOhm nach T1 und 150 Ohm zum TLC5925
    for i, x in enumerate(xs):
        k = i + 1
        yo = design.TRIAC_Y[i % 2]
        yp = yo + 5.04                                                 # Anschlussbeine
        T(f'OUT{k}', F, [(x, 6.0), (x, 11.0), (x, yo - 3.6)], 1.2)
        T('UX_F', F, [(x - 2.28, yp), (x - 2.28, yp + 1.6)], 0.8)
        via(board, 'UX_F', x - 2.28, yp + 1.6, 1.0, 0.5)
        T('UX_F', B, [(x - 2.28, yp + 1.6), (x - 2.28, 40.6)], 0.8)
        T('UX_F', F, [(x - 2.28, yp + 0.86), (x - 0.83, yp + 0.86)], 0.4)
        T(f'G{k}', F, [(x + 0.83, yp + 0.86), (x + 2.28, yp + 0.86)], 0.3)
        T(f'G{k}', F, [(x + 2.28, yp), (x + 2.28, 44.17)], 0.25)
    base_island_tracks(board)


def base_island_tracks(board):
    """KNX-Insel von Hand verlegt (gesperrt). Reihenfolge der Leitungen am Stecker X1 und am Isolator ist
    verschieden: MISO und /OE-Rückmeldung bleiben oben, die übrigen wechseln hinter der KNX-Klemme nach unten."""
    T = lambda net, layer, pts, w=0.25: track(board, net, layer, pts, w)
    Vi = lambda net, x, y: via(board, net, x, y, 0.6, 0.3)
    F, B = 'F.Cu', 'B.Cu'
    T('KNX_N', F, [(80, 65.46), (81.27, 66.73), (81.27, 70.0)], 0.4); Vi('KNX_N', 81.27, 70.0)
    T('KNX_N', B, [(81.27, 70.0), (81.27, 71.5), (84.9, 75.13), (84.9, 76.4)], 0.4)
    T('KNX_P', B, [(80, 68), (80, 78.5), (83.65, 82.15), (84.9, 82.15)], 0.4)
    T('F_3V3', B, [(85.08, 65.46), (83.81, 66.73), (79.0, 66.73), (78.77, 66.96), (78.77, 83.81)], 0.3)
    Vi('F_3V3', 78.77, 83.81); T('F_3V3', F, [(78.77, 83.81), (77.88, 83.81), (77.25, 84.44)], 0.3)
    Vi('F_3V3', 78.77, 73.07); T('F_3V3', F, [(78.77, 73.07), (77.3, 73.07)], 0.3)          # Stützkondensator C9
    T('F_3V3', F, [(85.08, 65.46), (86.35, 66.73), (96.4, 66.73), (97.06, 67.39), (97.45, 67.39)], 0.3)   # R6
    T('F_MISO', F, [(77.25, 76.83), (79.2, 76.83), (82.03, 74.0), (86.5, 74.0), (90.16, 70.34), (90.16, 68)])
    T('F_IRQ', F, [(77.25, 78.09), (79.6, 78.09), (83.09, 74.6), (87.23, 74.6), (91.43, 70.4)]); Vi('F_IRQ', 91.43, 70.4)
    T('F_IRQ', B, [(91.43, 70.4), (91.43, 67.2), (92.7, 65.93), (92.7, 65.46)])
    T('F_CS_ADC', F, [(77.25, 79.36), (79.3, 79.36), (80.46, 78.2), (88.89, 78.2)]); Vi('F_CS_ADC', 88.89, 78.2)
    T('F_CS_ADC', B, [(88.89, 78.2), (88.89, 67.6), (89.9, 66.59), (90.16, 66.59), (90.16, 65.46)])
    T('F_MOSI', F, [(77.25, 80.64), (79.9, 80.64), (81.64, 78.9), (86.6, 78.9)]); Vi('F_MOSI', 86.6, 78.9)
    T('F_MOSI', B, [(86.6, 78.9), (86.6, 70.2), (86.35, 69.95), (86.35, 67.62), (87.39, 66.59), (87.62, 66.59),
                    (87.62, 65.46)])
    T('F_SCK', F, [(77.25, 81.91), (80.5, 81.91), (82.81, 79.6), (87.62, 79.6)]); Vi('F_SCK', 87.62, 79.6)
    T('F_SCK', B, [(87.62, 79.6), (87.62, 68)])
    T('F_LATCH', F, [(77.25, 83.17), (81.1, 83.17), (83.97, 80.3), (89.3, 80.3)]); Vi('F_LATCH', 89.3, 80.3)
    T('F_LATCH', B, [(89.3, 80.3), (89.6, 80.0), (89.6, 73.3), (92.7, 70.2), (92.7, 68)])
    # 1-Wire: Schutzdiode U4 und Widerstände R6/R8 rechts neben X1 (Oberseite)
    T('OW_IO', B, [(95.24, 68), (95.24, 69.13), (94.5, 69.87), (94.5, 80)], 0.4)
    T('OW_IO', F, [(98.35, 68.04), (98.35, 69.6)], 0.3); Vi('OW_IO', 98.35, 69.6)
    T('OW_IO', B, [(98.35, 69.6), (94.77, 69.6)], 0.3)
    T('OW_VDD', B, [(98, 75), (98, 80)], 0.4)
    T('OW_VDD', F, [(100.25, 68.04), (100.25, 72.5), (98, 74.75), (98, 75)], 0.3)
    T('OW_VDD', F, [(97.45, 68.41), (97.45, 74.45), (98, 75)], 0.3)
    T('BASE_ID', F, [(95.24, 65.46), (96.2, 65.46), (96.95, 66.21), (97.45, 66.21)])
    T('GNDK', F, [(97.45, 65.19), (98.6, 65.19), (99.0, 65.6), (99.3, 65.6)]); T('GNDK', F, [(99.3, 65.6), (100.2, 65.35)])
    T('GNDK', F, [(82.54, 65.46), (82.54, 68)], 0.4); T('GNDK', B, [(91, 75), (91, 80)], 0.4)
    for x, y in [(100.2, 65.35), (83.4, 70.5), (93.0, 82.8), (99.4, 71.2), (82.5, 84.3), (96.25, 81.5), (93.2, 73.5),
                 (81.2, 73.8)]:
        Vi('GNDK', x, y)                     # Masseflächen beider Lagen verbinden


def base_extra(board, nets):
    """Grundplatine v2.0 (Triac): Schlitze, Sperrflächen (Netzteil-Eingang und KNX-Insel), feste Leitungen."""
    W, H = 101.0, 86.0
    # --- Frässchlitze unter den Trennbauteilen
    add_slot(board, 71.6, 75.0, 73.6, 85.0)                     # ISO7762 (KNX-Insel <-> Basis auf Ux-Potential)
    add_slot(board, 49.8, 69.0, 51.0, 85.0)                     # Netzteil: Netz <-> Ausgang
    # --- Netzteil-Eingang L/N: 6 mm zu allem anderen (DRC-Regel), hier zusätzlich als Sperrflächen für Leiterbahnen
    add_keepout(board, [(17.7, 62.6), (46.6, 62.6), (46.6, 70.4), (17.7, 70.4)], 'Barriere Netz oben')
    add_keepout(board, [(46.6, 62.6), (54.3, 62.6), (54.3, H), (46.6, H)], 'Barriere Netzteil')
    add_keepout(board, [(18.5, 70.4), (36.0, 70.4), (36.0, H), (18.5, H)], 'Netz nur oben', layers=('B.Cu',))
    add_keepout(board, [(0, 85.45), (W, 85.45), (W, H), (0, H)], 'Rand unten')
    # --- KNX-Insel: verstärkte Trennung, 8 mm zu allem anderen (DRC-Regel) + Sperrfläche für Leiterbahnen
    add_keepout(board, [(67.7, 56.7), (W, 56.7), (W, 64.5), (75.5, 64.5), (75.5, H), (68.7, H), (68.7, 74.6), (67.7, 74.6)],
                'Trennung KNX-Insel')
    base_tracks(board)
    # --- Masseflächen: Basis-Logik (GND = Ux - 5 V) und KNX-Insel (GNDK)
    logik = [(13.3, 43.4), (97.5, 43.4), (97.5, 56.4), (67.4, 56.4), (67.4, 85.7), (54.6, 85.7), (54.6, 62.3), (13.3, 62.3)]
    add_zone(board, 'GND', 'B.Cu', logik, 0.3)
    add_zone(board, 'GND', 'F.Cu', logik, 0.3)
    knx = [(76.6, 64.7), (100.7, 64.7), (100.7, 85.7), (76.6, 85.7)]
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
    txt('HZA-12 Basis v2.1', 32.0, 59.6, 1.2)
    txt('ACHTUNG: ganze Platine auf Ux-Potential', 36.0, 61.4, 0.9)
    txt('KNX/SELV', 90.0, 70.2, 0.8)
    for k, x in enumerate(design.OUT_X):
        txt(f'{k+1}', x + 3.6, design.TRIAC_Y[k % 2] - 2.0, 0.8)
    for x, s_ in ((5.25, 'Ux'), (8.75, 'Ux'), (12.25, 'Nx'), (15.75, 'Nx'), (24.9, 'L'), (28.4, 'L'), (31.9, 'N'), (35.4, 'N')):
        txt(s_, x, 71.8 if x > 20 else 73.2, 0.8)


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
