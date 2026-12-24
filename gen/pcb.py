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
        'LSW': dict(clearance=0.3, track_width=0.5, via_diameter=1.0, via_drill=0.5),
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
    if B.name == 'HZA12_Base':
        write_dru(os.path.join(d, B.name + '.kicad_dru'))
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


# ------------------------------------------------------------------ base extras (v4.0, 8 TE)
DRU = """(version 1)
# HZA-12 Grundplatine v4.0 (8 TE) – Abstände; spätere Regeln haben Vorrang. Erzeugt von gen/pcb.py.
# Netz (Klassen HV und LSW: L, Ventile, N, Gates) gegen Schutzkleinspannung (KNX, 1-Wire, Logik): verstärkte Isolierung.
# 230 V, Überspannungskategorie III, Verschmutzungsgrad 2: 6 kV Bemessungsstoßspannung -> 5,5 mm Luftstrecke,
# Kriechstrecke 2 x 3,2 mm. Auf der Platine überall 6,4 mm; dieselbe Regel gilt für Kupferflächen.
# Lagenwechsel: Netz auf der Unterseite darf unter Schutzkleinspannung auf der Oberseite hindurch (1,6 mm FR4).
(rule "Netz <-> Schutzkleinspannung 6,4 mm (verstaerkt)"
  (condition "(A.NetClass == 'HV' || A.NetClass == 'LSW') && B.NetClass != 'HV' && B.NetClass != 'LSW' && B.NetName != ''")
  (constraint clearance (min 6.4mm)))
(rule "Netz L <-> N 2 mm (Klemmenraster ausgenommen)"
  (condition "A.NetClass == 'LSW' && B.NetName == 'N_IN' && !(A.Type == 'Pad' && B.Type == 'Pad')")
  (constraint clearance (min 2.0mm)))
(rule "Optokoppler: Padreihen 6,16 mm, Schlitz dazwischen (Bauteil nach VDE 0884 geprueft)"
  (condition "(A.NetClass == 'HV' || A.NetClass == 'LSW') && B.NetClass != 'HV' && B.NetClass != 'LSW' && B.NetName != '' && A.Type == 'Pad' && B.Type == 'Pad' && (%s)")
  (constraint clearance (min 6.0mm)))
(rule "Optokoppler: Pin 5 (Substrat, nicht angeschlossen) gegen die Nachbarpins"
  (condition "B.NetName == '' && A.Type == 'Pad' && B.Type == 'Pad' && (%s)")
  (constraint clearance (min 0.2mm)))
(rule "Ventil <-> Ausgang des Optokopplers im selben Kanal (ueber 330 Ohm verbunden, gleiches Potential)"
  (condition "%s")
  (constraint clearance (min 0.3mm)))
"""


def write_dru(path):
    opt = ' || '.join(f"(A.insideCourtyard('U{30+k}') && B.insideCourtyard('U{30+k}'))" for k in range(1, 13))
    same = ' || '.join(f"(A.NetName == 'OUT{k}' && B.NetName == 'OPT{k}')" for k in range(1, 13))
    open(path, 'w').write(DRU % (opt, opt, same))


def base_tracks(board):
    """Fest verlegt (gesperrt): alle Netzleitungen. Der Autorouter verlegt nur die Schutzkleinspannung."""
    T = lambda net, layer, pts, w: track(board, net, layer, pts, w)
    F, Bc = 'F.Cu', 'B.Cu'
    D = design
    xs = D.A_X
    # ---------- N: Schiene oben zwischen den Lötstiftreihen (Unterseite), rechts senkrecht nach unten zu J4
    T('N_IN', Bc, [(xs[0] + 5.0, D.N_RAIL_Y), (D.X_N, D.N_RAIL_Y)], 1.5)
    for x in xs:
        T('N_IN', Bc, [(x + 5.0, 5.55), (x + 5.0, 13.75)], 1.2)
    T('N_IN', Bc, [(D.X_N, D.N_RAIL_Y), (D.X_N, D.J4_Y), (D.J4_X + 15.0, D.J4_Y)], 1.2)
    T('N_IN', Bc, [(D.J4_X + 10.0, D.J4_Y), (D.J4_X + 15.0, D.J4_Y)], 1.2)
    T('N_IN', F, [(D.J4_X + 10.0, D.J4_Y + 8.2), (D.J4_X + 15.0, D.J4_Y + 8.2)], 1.2)
    for dx, n in ((0.0, 'L_IN'), (5.0, 'L_IN'), (10.0, 'N_IN'), (15.0, 'N_IN')):
        T(n, F if n == 'L_IN' else Bc, [(D.J4_X + dx, D.J4_Y), (D.J4_X + dx, D.J4_Y + 8.2)], 1.2)   # beide Stifte je Pol
    # Varistor RV1: Pin 1 (N) über die Oberseite zur N-Zuleitung, Pin 2 sitzt auf der L-Leitung
    T('N_IN', F, [(D.RV_X, D.RV_Y), (D.X_N, D.RV_Y)], 1.0)
    via(board, 'N_IN', D.X_N, D.RV_Y, 1.0, 0.5)
    # ---------- L: Klemme J4 -> Sicherung (Clip FH2 .. Clip FH1) -> Primärdraht des Wandlers -> L-Schiene
    T('L_IN', F, [(D.J4_X, D.J4_Y + 8.2), (D.J4_X + 5.0, D.J4_Y + 8.2)], 1.2)
    T('L_IN', F, [(D.J4_X, D.J4_Y), (D.J4_X + 5.0, D.J4_Y)], 1.2)
    T('L_IN', F, [(D.FH2_X, D.FH_Y), (D.FH2_X + 4.6, D.FH_Y), (D.FH2_X + 6.1, D.J4_Y + 8.2), (D.J4_X, D.J4_Y + 8.2)], 1.2)
    T('L_F', F, [(D.FH1_X, D.FH_Y), (D.FH1_X + 4.6, D.FH_Y)], 1.2)
    T('L_F', F, [(D.FH1_X + 4.6, D.FH_Y), (D.FH1_X + 4.6, 78.0), (D.CT_X, 78.0), (D.CT_X, D.CT_Y + 11.0)], 1.0)
    # L hinter dem Wandler: Unterseite, unter der LED-Seite der Kanäle 10-12 hindurch zur Schiene der Triacs
    T('L_SW', Bc, [(D.CT_X, D.CT_Y - 11.0), (D.X_LSW, D.CT_Y - 11.0), (D.X_LSW, D.L_RAIL_Y)], 1.2)
    T('L_SW', Bc, [(xs[0] + D.TRIAC_DX + D.VIA_DX, D.L_RAIL_Y), (D.X_LSW, D.L_RAIL_Y)], 1.2)
    # ---------- je Kanal
    for i, xa in enumerate(xs):
        k = i + 1
        xt = xa + D.TRIAC_DX
        yl = D.TRIAC_Y + 5.04                                        # Mitte der Anschlussbeine
        yo = D.OPTO_Y - 4.38                                         # Triac-Seite des Optokopplers
        T(f'OUT{k}', F, [(xa, 5.55), (xa, 13.75), (xa, D.TRIAC_Y - 3.9)], 1.0)   # beide Stifte der Klemme -> Kühlfahne (T2)
        T(f'OUT{k}', F, [(xa - 1.2, D.RA_Y - 0.825), (xa + D.RA_DX, D.RA_Y - 0.825)], 0.4)   # -> 330 Ohm
        T(f'OPT{k}', F, [(xa + D.RA_DX, D.RA_Y + 0.825), (xa + D.RA_DX, yo), (xt - 2.54, yo)], 0.4)
        T(f'GATE{k}', F, [(xt + 0.825, D.RGK_Y), (xt + 2.28, D.RGK_Y)], 0.4)
        T(f'GATE{k}', F, [(xt + 2.28, yl), (xt + 2.28, yo - 1.6), (xt + 2.54, yo - 0.8)], 0.4)
        T('L_SW', F, [(xt - 0.825, D.RGK_Y), (xt - 2.28, D.RGK_Y)], 0.4)
        T('L_SW', F, [(xt - 2.28, yl), (xt + D.VIA_DX, D.VIA_Y)], 0.6)
        via(board, 'L_SW', xt + D.VIA_DX, D.VIA_Y, 1.0, 0.5)
    # ---------- Sekundärseite des Wandlers (Schutzkleinspannung): S2 unter dem Wandler durch zur Bürde
    T('CT_S', Bc, [(D.CT_X + 5.9, D.CT_Y), (D.CT_X + 4.4, D.CT_Y + 2.6), (D.CT_X - 8.0, D.CT_Y + 2.6)], 0.3)
    via(board, 'CT_S', D.CT_X - 8.0, D.CT_Y + 2.6, 0.6, 0.3)


# Bereiche, aus denen der Autorouter die Schutzkleinspannung heraushält (nur während des Routens, siehe route_base.sh):
# alles Netz plus 6,4 mm. (x0, y0, x1, y1, Lagen)
ROUTE_KEEPOUT = [
    (0.0, 0.0, 136.0, 40.8, ('F.Cu', 'B.Cu')),          # Klemmen, Triacs, Triac-Seite der Optokoppler, L-Schiene
    (97.35, 45.35, 136.0, 60.65, ('F.Cu', 'B.Cu')),     # Primärdraht oben, L hinter dem Wandler
    (112.4, 60.65, 136.0, 86.0, ('F.Cu', 'B.Cu')),      # Varistor, J4, N-Zuleitung
    (97.35, 67.35, 112.4, 86.0, ('F.Cu', 'B.Cu')),      # Primärdraht unten, Sicherung
    (78.45, 71.1, 97.35, 86.0, ('F.Cu', 'B.Cu')),       # Sicherung
    (124.5, 40.8, 136.0, 45.35, ('B.Cu',)),             # L-Zuleitung am rechten Rand (Unterseite)
]


def add_route_keepouts(board):
    for (x0, y0, x1, y1, ls) in ROUTE_KEEPOUT:
        add_keepout(board, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'Routing-Sperre', layers=ls)


def base_extra(board, nets):
    """Grundplatine v4.0 (8 TE): feste Netzleitungen, Masseflächen der Schutzkleinspannung, Beschriftung."""
    W, H = design.W8, design.H8
    add_keepout(board, [(0, 85.45), (W, 85.45), (W, H), (0, H)], 'Rand unten')
    base_tracks(board)
    # Massefläche nur im Bereich der Schutzkleinspannung (nicht über den Netzleitungen rechts und unten)
    selv = [(0.4, 41.0), (124.0, 41.0), (124.0, 45.3), (97.3, 45.3), (97.3, 71.0), (78.4, 71.0), (78.4, H - 0.6), (0.4, H - 0.6)]
    add_zone(board, 'GND', 'B.Cu', selv, 0.3)
    add_zone(board, 'GND', 'F.Cu', selv, 0.3)

    def txt(s, x, y, size=1.0, layer=pcbnew.F_SilkS, rot=0):
        t = pcbnew.PCB_TEXT(board)
        t.SetText(s)
        t.SetPosition(V(x, y))
        t.SetTextSize(S(size, size))
        t.SetTextThickness(MM(size * 0.15))
        t.SetLayer(layer)
        if rot:
            t.SetTextAngleDegrees(rot)
        board.Add(t)
    txt('HZA-12 Basis v4.0 · 8 TE', 52.0, 70.0, 1.2)
    txt('Antriebe 230 V oder 24 V AC', 52.0, 72.0, 0.9)
    txt('NETZSPANNUNG oberhalb und rechts', 50.0, 74.0, 0.9)
    txt('F1: 5x20 mm, 2 A flink', 96.2, 85.0, 0.8)
    txt('TR1: Primärdraht 1,5 mm² von Hand durchführen', 52.0, 76.0, 0.8)
    for k, xa in enumerate(design.A_X):
        txt(f'{k+1}', xa + 2.5, 15.9, 0.9)
    for x, s_ in ((0, 'L'), (5, 'L'), (10, 'N'), (15, 'N')):
        txt(s_, design.J4_X + x, 70.6, 0.9)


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
