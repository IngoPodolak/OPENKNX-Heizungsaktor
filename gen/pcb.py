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
CS = [21.0 + 6.6 * i for i in range(12)]


def base_strips(board):
    """Kanaltrennung: 0,8 mm breite Sperrstreifen zwischen den Kanälen (Funktionsisolierung 230 V Kanal <-> Kanal)."""
    for c in [CS[0] - 6.6] + CS:
        x = c + 3.3
        add_keepout(board, [(x - 0.4, 16.9), (x + 0.4, 16.9), (x + 0.4, 50.6), (x - 0.4, 50.6)], 'Kanaltrennung')


def base_island_tracks(board):
    """KNX-Insel von Hand verlegt (gesperrt): Busleitung, 3V3, die sechs Leitungen des Isolators zum
    Flachbandstecker X1, 1-Wire. Reihenfolge am Stecker und am Isolator ist verschieden, deshalb liegen
    MISO und /OE-Rückmeldung oben, die übrigen wechseln hinter der KNX-Klemme auf die Unterseite."""
    T = lambda net, layer, pts, w=0.25: track(board, net, layer, pts, w)
    Vi = lambda net, x, y: via(board, net, x, y, 0.6, 0.3)
    F, B = 'F.Cu', 'B.Cu'
    T('KNX_N', F, [(80, 65.46), (81.27, 66.73), (81.27, 70.0)], 0.4); Vi('KNX_N', 81.27, 70.0)
    T('KNX_N', B, [(81.27, 70.0), (81.27, 71.5), (84.9, 75.13), (84.9, 76.4)], 0.4)
    T('KNX_P', B, [(80, 68), (80, 78.5), (83.65, 82.15), (84.9, 82.15)], 0.4)
    T('F_3V3', B, [(85.08, 65.46), (83.81, 66.73), (79.0, 66.73), (78.77, 66.96), (78.77, 83.81), (77.21, 83.81),
                   (76.42, 84.6)], 0.3)
    Vi('F_3V3', 78.77, 83.81); T('F_3V3', F, [(78.77, 83.81), (77.88, 83.81), (77.25, 84.44)], 0.3)
    T('F_3V3', F, [(85.08, 65.46), (86.35, 66.73), (97.0, 66.73), (97.0, 69.9)], 0.3); Vi('F_3V3', 97.0, 69.9)
    T('F_3V3', B, [(97.0, 69.9), (97.6, 70.5), (97.6, 71.38)], 0.3)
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
    T('OW_IO', B, [(95.24, 68), (95.24, 69.13), (94.5, 69.87), (94.5, 80)], 0.4)
    T('OW_IO', B, [(94.5, 76.56), (95.3, 76.56)], 0.4)
    T('OW_VDD', B, [(98, 75), (98, 80)], 0.4); T('OW_VDD', B, [(98, 76.56), (97.2, 76.56)], 0.4)
    T('OW_VDD', B, [(97.6, 73.03), (97.6, 74.2), (98, 74.6), (98, 75)], 0.4)
    T('BASE_ID', F, [(95.24, 65.46), (97.03, 65.46), (98.8, 67.22)])
    T('GNDK', F, [(82.54, 65.46), (82.54, 68)], 0.4); T('GNDK', B, [(91, 75), (91, 80)], 0.4)
    T('GNDK', B, [(96.25, 78.44), (96.25, 81.5)], 0.4)
    for x, y in [(83.4, 70.5), (93.0, 82.8), (99.6, 70.0), (82.5, 84.3), (96.25, 81.5), (93.2, 73.5), (81.2, 73.8)]:
        Vi('GNDK', x, y)                     # Masseflächen beider Lagen verbinden


def base_wd_tracks(board):
    """Wächter U7 (SSOP-8, Unterseite) mit R7/C7 von Hand verlegt (gesperrt)."""
    T = lambda net, pts, w=0.2, layer='B.Cu': track(board, net, layer, pts, w)
    T('B_LATCH', [(66.19, 82.22), (66.19, 83.125), (66.6, 83.125)])
    via(board, '+5V', 67.8, 84.1, 0.6, 0.3); T('+5V', [(67.2, 83.775), (67.8, 84.1), (67.2, 84.425)], 0.25)
    T('GND', [(66.6, 85.075), (68.6, 85.075)], 0.25)
    via(board, '+5V', 64.7, 84.42, 0.6, 0.3)
    T('+5V', [(64.7, 84.42), (64.3, 84.02), (64.3, 82.6), (64.03, 82.33), (64.03, 82.1)], 0.25)
    T('+5V', [(64.3, 83.125), (63.2, 83.125)], 0.25)
    T('WD_RC', [(63.2, 83.775), (62.4, 83.775), (62.0, 83.5), (61.6, 83.225)])
    T('WD_RC', [(61.6, 83.225), (61.6, 82.5), (62.0, 82.1), (62.38, 82.1)])
    T('WD_C', [(63.2, 84.425), (62.4, 84.425), (62.0, 84.6), (61.6, 84.775)])


def base_supply_tracks(board):
    """Zuleitungen Nx und Ux (vor der Sicherung) am linken Rand. Zwischen Ux-Zuleitung und Nx bleiben auf jeder
    Lage 2,5 mm, an der Engstelle neben dem Stromsensor 1,5 mm (Leiter gegen Leiter vor der Sicherung); wo beide übereinander liegen, trennt die Platine."""
    # ---------- Nx: Sammelschiene oben, Zuleitung am linken Rand (Unterseite)
    npins = [13.75 + 7 * k + 3.5 for k in range(6)] + [57.25 + 7 * k + 3.5 for k in range(6)]
    track(board, 'NX', 'B.Cu', [(2.0, 3.0), (npins[-1], 3.0)], 2.0)
    for x in npins:
        track(board, 'NX', 'B.Cu', [(x, 3.0), (x, 6.0)], 1.2)
        track(board, 'NX', 'B.Cu', [(x, 6.0), (x, 11.0)], 1.0)
    track(board, 'NX', 'B.Cu', [(2.0, 3.3), (0.95, 4.35), (0.95, 35.0), (4.3, 38.35)], 1.2)
    track(board, 'NX', 'B.Cu', [(4.3, 38.35), (4.3, 54.9)], 1.0)
    # Engstelle neben dem Stromsensor: 8 mm zur Durchkontaktierung I_RAW (Kleinspannung) haben Vorrang
    track(board, 'NX', 'B.Cu', [(4.3, 54.9), (3.0, 56.2), (3.0, 65.7), (4.3, 67.0)], 0.8)
    track(board, 'NX', 'B.Cu', [(4.3, 67.0), (4.3, 71.1), (15.75, 71.1), (15.75, 80.0)], 1.0)
    track(board, 'NX', 'B.Cu', [(12.25, 71.1), (12.25, 80.0)], 1.0)
    # Varistor RV1 (Nx-Seite) über die Oberseite, 2,7 mm Abstand zum Sicherungseingang
    via(board, 'NX', 0.95, 15.6, 0.8, 0.4)
    track(board, 'NX', 'F.Cu', [(0.95, 15.6), (14.8, 15.6), (14.8, 19.5)], 0.8)
    # ---------- Ux: Klemme -> linker Rand (Unterseite) -> 4 Durchkontaktierungen -> Oberseite -> Sicherung F1
    track(board, 'UX_IN', 'B.Cu', [(5.25, 80.0), (5.25, 75.0)], 1.0)
    track(board, 'UX_IN', 'B.Cu', [(8.75, 80.0), (8.75, 75.0), (0.8, 75.0), (0.8, 67.8)], 1.0)
    track(board, 'UX_IN', 'B.Cu', [(0.8, 67.8), (0.7, 67.7), (0.7, 54.2), (0.8, 54.1)], 0.8)
    track(board, 'UX_IN', 'B.Cu', [(0.8, 54.1), (0.8, 42.1)], 1.0)
    for y in (46.0, 44.7, 43.4, 42.1):
        via(board, 'UX_IN', 0.8, y, 0.8, 0.4)
    track(board, 'UX_IN', 'F.Cu', [(0.8, 46.0), (0.8, 42.1)], 1.0)
    track(board, 'UX_IN', 'F.Cu', [(1.3, 46.0), (1.3, 19.7), (4.9, 19.7)], 1.4)


def base_power_tracks(board):
    """Alle Leitungen mit Laststrom fest verlegt (gesperrt): Nx- und Ux-Zuleitung, Sicherung, Stromsensor,
    Sammelschienen, Abgänge und je Kanal Brücke -> MOSFET -> Shunt -> Brücke. Der Autorouter verlegt nur noch
    die dünnen Steuerleitungen."""
    cs = CS
    base_supply_tracks(board)
    # ---------- Ux hinter der Sicherung: F1 -> ACS724 IP- (links) ... ACS724 IP+ (rechts) -> RV1 -> Schiene
    track(board, 'UX_FU', 'F.Cu', [(4.89, 24.78), (4.89, 27.0), (9.46, 31.57), (9.46, 48.6)], 1.6)
    track(board, 'UX_FU', 'F.Cu', [(7.555, 48.6), (11.365, 48.6)], 1.0)
    for x in (7.555, 8.825, 10.095, 11.365):
        track(board, 'UX_FU', 'F.Cu', [(x, 48.6), (x, 49.6)], 0.6)
    track(board, 'UX_F', 'F.Cu', [(13.17, 27.0), (14.54, 28.4), (14.54, 48.6)], 1.6)
    track(board, 'UX_F', 'F.Cu', [(12.635, 48.6), (16.445, 48.6)], 1.0)
    for x in (12.635, 13.905, 15.175, 16.445):
        track(board, 'UX_F', 'F.Cu', [(x, 48.6), (x, 49.6)], 0.6)
    track(board, 'UX_F', 'B.Cu', [(13.17, 27.0), (11.6, 25.4), (11.6, 15.0)], 1.6)
    track(board, 'UX_F', 'B.Cu', [(11.6, 15.0), (cs[-1] + 2.0, 15.0)], 2.0)
    # ---------- Abgänge OUT_k: Klemme A_k -> Brücke, Ux-Schiene -> Brücke
    xa = [13.75 + 7 * k for k in range(6)] + [57.25 + 7 * k for k in range(6)]
    for k, (x_a, c) in enumerate(zip(xa, cs)):
        track(board, f'OUT{k+1}', 'F.Cu', [(x_a, 6.0), (x_a, 11.0), (x_a, 13.4), (c - 2.0, 13.4), (c - 2.0, 17.775)], 0.7)
    for c in cs:
        via(board, 'UX_F', c + 2.0, 16.25)
        track(board, 'UX_F', 'B.Cu', [(c + 2.0, 15.0), (c + 2.0, 16.25)], 1.0)
        track(board, 'UX_F', 'F.Cu', [(c + 2.0, 16.25), (c + 2.0, 17.775)], 0.8)
    # ---------- Leistungspfad je Kanal
    for i, c in enumerate(cs):
        k = i + 1
        DCP, DCN, SRC = f'DCP{k}', f'DCN{k}', f'SRC{k}'
        P = lambda pts: [(c + x, y) for x, y in pts]
        if i % 2 == 0:      # Typ A: MOSFET oben (Drain direkt an der Brücke), Kleinteile darunter
            track(board, DCP, 'F.Cu', P([(-2.0, 23.73), (-2.0, 25.2), (-1.2, 26.0)]), 0.7)
            # Source -> Shunt (Unterseite, zwei Durchkontaktierungen)
            track(board, SRC, 'F.Cu', P([(2.3, 32.75), (2.3, 30.7)]), 0.7)
            via(board, SRC, c + 2.3, 30.7, 0.8, 0.4)
            track(board, SRC, 'B.Cu', P([(2.3, 30.7), (2.3, 35.9), (0.05, 38.15)]), 0.7)
            via(board, SRC, c + 0.05, 38.15, 0.6, 0.3)
            track(board, SRC, 'F.Cu', P([(0.05, 38.15), (-1.3, 38.16)]), 0.6)
            # Shunt -> Brücke Minus (unter dem MOSFET hindurch, dann Unterseite)
            track(board, DCN, 'F.Cu', P([(-1.3, 35.24), (-0.6, 34.54), (-0.6, 29.6)]), 0.6)
            via(board, DCN, c - 0.6, 29.6, 0.8, 0.4)
            track(board, DCN, 'B.Cu', P([(-0.6, 29.6), (2.0, 27.0), (2.0, 22.4)]), 0.7)
            via(board, DCN, c + 2.0, 22.4, 0.8, 0.4)
            track(board, DCN, 'F.Cu', P([(2.0, 22.4), (2.0, 23.73)]), 0.6)
        else:               # Typ B: Kleinteile oben, MOSFET unten
            track(board, DCP, 'F.Cu', P([(-2.0, 23.73), (-2.0, 25.0)]), 0.6)
            via(board, DCP, c - 2.0, 25.0)
            track(board, DCP, 'B.Cu', P([(-2.0, 25.0), (-2.0, 45.6), (0.0, 47.6)]), 0.6)
            via(board, DCP, c, 47.6)
            track(board, DCP, 'F.Cu', P([(0.0, 47.6), (0.0, 45.6)]), 0.8)
            track(board, SRC, 'F.Cu', P([(-2.4, 38.6), (-2.4, 30.16), (-1.5, 30.16)]), 0.6)
            track(board, DCN, 'F.Cu', P([(-0.7, 27.24), (-0.4, 26.9), (-0.4, 26.2), (0.0, 25.8), (2.0, 25.8), (2.0, 23.73)]), 0.6)


def base_ctrl_tracks(board):
    """Typ-B-Kanäle: Gate und DCN am MOSFET vorbei zum TLP3910 (Unterseite), fest verlegt."""
    for i, c in enumerate(CS):
        if i % 2 == 0:
            continue
        k = i + 1
        DCN, G = f'DCN{k}', f'G{k}'
        P = lambda pts: [(c + x, y) for x, y in pts]
        via(board, DCN, c + 0.9, 42.9, 0.6, 0.3)
        track(board, DCN, 'B.Cu', P([(0.9, 42.9), (1.8, 43.8), (1.8, 48.2)]), 0.3)
        via(board, DCN, c + 1.8, 48.2, 0.6, 0.3)
        track(board, DCN, 'F.Cu', P([(1.8, 48.2), (1.27, 49.3), (1.27, 49.85)]), 0.3)
        track(board, G, 'F.Cu', P([(2.3, 39.5), (2.3, 40.45)]), 0.3)
        via(board, G, c + 2.3, 40.45, 0.6, 0.3)
        track(board, G, 'B.Cu', P([(2.3, 40.45), (2.6, 40.9), (2.6, 48.6), (2.1, 49.1), (-2.3, 49.1)]), 0.3)
        via(board, G, c - 2.3, 49.1, 0.6, 0.3)
        track(board, G, 'F.Cu', P([(-2.3, 49.1), (-1.9, 49.5), (-1.4, 49.6)]), 0.3)


def base_extra(board, nets):
    """Grundplatine v1.2: Slots, Sperrflächen (Trennung HV / Netz / Basis-SELV / KNX-Insel), feste HV-Leitungen."""
    W, H = 101.0, 86.0
    cs = [21.0 + 6.6 * i for i in range(12)]
    # --- Frässchlitze unter den Trennbauteilen
    for c in cs:
        add_slot(board, c - 1.4, 54.1, c + 1.4, 55.1)          # TLP3910
    add_slot(board, 8.0, 54.1, 16.0, 55.1)                      # ACS724
    add_slot(board, 71.6, 75.0, 73.6, 85.0)                     # ISO7762 (KNX-Insel <-> Basis-SELV)
    add_slot(board, 49.8, 69.0, 51.0, 85.0)                     # Netzteil: Netz <-> Basis-SELV
    # --- Barriere HV <-> SELV (beide Lagen), links bleibt der Kanal für die Ux/Nx-Leitungen frei (nur Unterseite)
    add_keepout(board, [(4.9, 50.6), (W, 50.6), (W, 58.9), (4.9, 58.9)], 'Barriere HV/SELV')
    add_keepout(board, [(0, 50.6), (3.2, 50.6), (3.2, 62.6), (0, 62.6)], 'HV-Kanal links (oben frei)', layers=('F.Cu',))
    add_keepout(board, [(3.6, 58.9), (11.4, 58.9), (11.4, 62.6), (3.6, 62.6)], 'Abstand HV-Kanal', layers=('B.Cu',))
    # --- Barriere Ux/Netz (unten) <-> SELV-Band und Basis-SELV
    add_keepout(board, [(4.9, 62.6), (46.6, 62.6), (46.6, 70.4), (4.9, 70.4)], 'Barriere unten')
    add_keepout(board, [(0, 62.6), (4.9, 62.6), (4.9, 70.4), (0, 70.4)], 'Barriere unten links', layers=('F.Cu',))
    add_keepout(board, [(46.6, 62.6), (54.3, 62.6), (54.3, H), (46.6, H)], 'Barriere Netzteil')
    add_keepout(board, [(18.5, 70.4), (36.0, 70.4), (36.0, H), (18.5, H)], 'Netz nur oben', layers=('B.Cu',))
    add_keepout(board, [(0, 85.45), (W, 85.45), (W, H), (0, H)], 'Rand unten')
    add_keepout(board, [(3.2, 58.9), (17.5, 58.9), (17.5, 60.4), (3.2, 60.4)], 'keine Vias an ACS724', tracks=False)
    # --- KNX-Insel (funktionale Trennung, >= 2 mm)
    add_keepout(board, [(70.6, 62.6), (75.4, 62.6), (75.4, H), (70.6, H)], 'Trennung KNX-Insel')
    add_keepout(board, [(70.6, 62.4), (W, 62.4), (W, 64.5), (70.6, 64.5)], 'Trennung KNX-Insel oben')
    base_strips(board)
    base_power_tracks(board)
    base_ctrl_tracks(board)
    base_island_tracks(board)
    base_wd_tracks(board)
    # --- Masseflächen: Basis-SELV (Band + rechts) und KNX-Insel (GNDK)
    selv = [(3.6, 59.2), (100.7, 59.2), (100.7, 62.1), (70.3, 62.1), (70.3, 85.7), (54.6, 85.7), (54.6, 62.3), (3.6, 62.3)]
    add_zone(board, 'GND', 'B.Cu', selv, 0.3)
    add_zone(board, 'GND', 'F.Cu', selv, 0.3)
    knx = [(75.7, 64.7), (100.7, 64.7), (100.7, 85.7), (75.7, 85.7)]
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
    txt('HZA-12 Basis v1.2', 30.0, 66.5, 1.2)
    txt('ACHTUNG 230V', 30.0, 68.6, 1.0)
    txt('KNX/SELV', 90.0, 70.2, 0.8)
    for k, c in enumerate(cs):
        txt(f'{k+1}', c, 50.9, 0.8)
    for x, s_ in ((5.25, 'Ux'), (8.75, 'Ux'), (12.25, 'Nx'), (15.75, 'Nx'), (24.9, 'L'), (28.4, 'L'), (31.9, 'N'), (35.4, 'N')):
        txt(s_, x, 71.8 if x > 20 else 74.0, 0.8, pcbnew.B_SilkS if False else pcbnew.F_SilkS)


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
