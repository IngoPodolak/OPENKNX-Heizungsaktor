"""Erzeugt flache KiCad-7-Schaltpläne (.kicad_sch) aus design.py.
Bauteile als Kästchen-Symbole, Verbindungen über Netz-Labels an den Pin-Enden."""
from paths import GEN, ROOT, KICAD, LIBDIR, FAB, CASE, pcb_path, board_dir
import uuid, math, json, sys
import design
from design import PT

G = 2.54
NS = uuid.UUID('6b3f6f0e-1c2d-4a7b-9b1e-2f6c1a0d4e11')


def U(*a):
    return str(uuid.uuid5(NS, '/'.join(map(str, a))))


def snap(v, g=G):
    return round(v / g) * g


def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"')


def geom(key):
    """Symbol geometry: returns (w, h, pins[(num,name,x,y,angle)]), lib coords (y up)."""
    p = PT[key]
    pins = p['pins']
    L = [x for x in pins if x[2] == 'L']
    R = [x for x in pins if x[2] == 'R']
    T = [x for x in pins if x[2] == 'T']
    B = [x for x in pins if x[2] == 'B']
    twopin = len(pins) == 2 and not L and not R
    if twopin:
        w, h = 2 * G, 4 * G
    else:
        ln = max([len(x[1]) for x in L] + [0])
        rn = max([len(x[1]) for x in R] + [0])
        w = max(4 * G, (ln + rn) * 1.1 + 2 * G, (max(len(T), len(B)) + 1) * G)
        w = math.ceil(w / (2 * G)) * 2 * G
        h = (max(len(L), len(R)) + 1) * G
        h = max(h, 2 * G * (1 if (T or B) else 1))
        h = math.ceil(h / (2 * G)) * 2 * G
    out = []
    for i, (n, nm, _) in enumerate(L):
        out.append((n, nm, -w / 2 - G, h / 2 - G * (i + 1), 0))
    for i, (n, nm, _) in enumerate(R):
        out.append((n, nm, w / 2 + G, h / 2 - G * (i + 1), 180))
    for i, (n, nm, _) in enumerate(T):
        x = -G * (len(T) - 1) / 2 + G * i
        out.append((n, nm, snap(x, G / 2) if len(T) > 1 else 0, h / 2 + G, 270))
    for i, (n, nm, _) in enumerate(B):
        x = -G * (len(B) - 1) / 2 + G * i
        out.append((n, nm, snap(x, G / 2) if len(B) > 1 else 0, -h / 2 - G, 90))
    return w, h, out, twopin


def lib_symbol(key):
    p = PT[key]
    w, h, pins, twopin = geom(key)
    s = [f'    (symbol "HZA:{key}" (in_bom yes) (on_board yes)']
    if twopin:
        s[0] += ' (pin_names hide) (pin_numbers hide)'
    s.append(f'      (property "Reference" "{p["sym"]}" (at {w/2+1:.2f} 0 0) (effects (font (size 1.27 1.27)) (justify left)))')
    s.append(f'      (property "Value" "{esc(key)}" (at {w/2+1:.2f} -2.54 0) (effects (font (size 1.27 1.27)) (justify left)))')
    s.append(f'      (property "Footprint" "{p["fp"]}" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))')
    s.append(f'      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))')
    s.append(f'      (symbol "{key}_0_1"')
    s.append(f'        (rectangle (start {-w/2:.2f} {h/2:.2f}) (end {w/2:.2f} {-h/2:.2f}) (stroke (width 0.254) (type default)) (fill (type background)))')
    s.append('      )')
    s.append(f'      (symbol "{key}_1_1"')
    for n, nm, x, y, a in pins:
        s.append(f'        (pin passive line (at {x:.2f} {y:.2f} {a}) (length 2.54) (name "{esc(nm or n)}" (effects (font (size 1.0 1.0)))) (number "{n}" (effects (font (size 1.0 1.0)))))')
    s.append('      )')
    s.append('    )')
    return '\n'.join(s)


def build(B, paper_min=(420, 297)):
    root = U(B.name, 'root')
    groups = B.groups + ['(ohne Gruppe)']
    bygroup = {g: [] for g in groups}
    for c in B.comps:
        bygroup[c.group or '(ohne Gruppe)'].append(c)
    items, labels, ncs, texts = [], [], [], []
    syminfo = {}
    TILE_W = 190.0
    PAGE_W = 0
    tiles = []
    # build tiles
    for g in groups:
        comps = bygroup[g]
        if not comps:
            continue
        placed = []
        x = y = 0.0
        rowh = 0.0
        for c in comps:
            w, h, pins, two = geom(c.part)
            lw = max([len(c.nets.get(n, '') or '') for n, *_ in pins] + [2]) * 1.2 + 4
            bw = w + 2 * G + 2 * lw + 6
            bh = h + 2 * G + (8 if any(pp[4] in (90, 270) for pp in pins) and not two else 0) + 10
            if two:
                bh = h + 2 * G + 2 * lw + 6
                bw = w + 22
            if x + bw > TILE_W and x > 0:
                x = 0
                y += rowh
                rowh = 0
            placed.append((c, x + bw / 2, y + bh / 2))
            x += bw
            rowh = max(rowh, bh)
        tiles.append((g, placed, TILE_W if len(placed) > 1 else x, y + rowh))
    # pack tiles
    PW = 4 * TILE_W + 50
    cx, cy, rowh = 20.0, 25.0, 0.0
    pos = []
    for g, placed, tw, th in tiles:
        tw = max(tw, 60)
        if cx + tw > PW and cx > 20:
            cx = 20
            cy += rowh + 15
            rowh = 0
        pos.append((g, placed, cx, cy, tw, th))
        cx += tw + 15
        rowh = max(rowh, th + 10)
    PH = cy + rowh + 20
    PW = max(PW, paper_min[0])
    PH = max(PH, paper_min[1])
    for g, placed, ox, oy, tw, th in pos:
        texts.append((g, ox, oy - 4, 3.0))
        items.append(f'  (polyline (pts (xy {ox-3:.2f} {oy-8:.2f}) (xy {ox+tw+3:.2f} {oy-8:.2f}) (xy {ox+tw+3:.2f} {oy+th+3:.2f}) (xy {ox-3:.2f} {oy+th+3:.2f}) (xy {ox-3:.2f} {oy-8:.2f})) (stroke (width 0.15) (type dash)) (uuid {U(B.name, "box", g)}))')
        for c, px, py in placed:
            sx, sy = snap(ox + px), snap(oy + py)
            w, h, pins, two = geom(c.part)
            su = U(B.name, 'sym', c.ref)
            syminfo[c.ref] = su
            p = PT[c.part]
            lcsc = c.lcsc if c.lcsc is not None else p['lcsc']
            s = [f'  (symbol (lib_id "HZA:{c.part}") (at {sx:.2f} {sy:.2f} 0) (unit 1) (in_bom yes) (on_board yes) (dnp no)',
                 f'    (uuid {su})',
                 f'    (property "Reference" "{c.ref}" (at {sx + w/2 + 1:.2f} {sy - h/2 - 1.5:.2f} 0) (effects (font (size 1.27 1.27)) (justify left)))',
                 f'    (property "Value" "{esc(c.val)}" (at {sx + w/2 + 1:.2f} {sy + h/2 + 2.5:.2f} 0) (effects (font (size 1.27 1.27)) (justify left)))',
                 f'    (property "Footprint" "{p["fp"]}" (at {sx:.2f} {sy:.2f} 0) (effects (font (size 1.27 1.27)) hide))',
                 f'    (property "Datasheet" "" (at {sx:.2f} {sy:.2f} 0) (effects (font (size 1.27 1.27)) hide))',
                 f'    (property "MPN" "{esc(p["mpn"])}" (at {sx:.2f} {sy:.2f} 0) (effects (font (size 1.27 1.27)) hide))',
                 f'    (property "LCSC" "{lcsc}" (at {sx:.2f} {sy:.2f} 0) (effects (font (size 1.27 1.27)) hide))']
            for n, nm, x, y, a in pins:
                s.append(f'    (pin "{n}" (uuid {U(B.name, "pin", c.ref, n)}))')
            s.append(f'    (instances (project "{B.name}" (path "/{root}" (reference "{c.ref}") (unit 1))))')
            s.append('  )')
            items.append('\n'.join(s))
            for n, nm, x, y, a in pins:
                X, Y = sx + x, sy - y
                net = c.nets.get(n)
                if not net:
                    ncs.append(f'  (no_connect (at {X:.2f} {Y:.2f}) (uuid {U(B.name, "nc", c.ref, n)}))')
                    continue
                ang, just = {0: (180, 'right'), 180: (0, 'left'), 270: (90, 'left'), 90: (270, 'right')}[a]
                labels.append(f'  (label "{esc(net)}" (at {X:.2f} {Y:.2f} {ang}) (fields_autoplaced) (effects (font (size 1.27 1.27)) (justify {just})) (uuid {U(B.name, "lbl", c.ref, n)}))')
    used = sorted(set(c.part for c in B.comps))
    out = ['(kicad_sch (version 20230121) (generator eeschema)', f'  (uuid {root})',
           f'  (paper "User" {math.ceil(PW)} {math.ceil(PH)})',
           '  (title_block', f'    (title "{B.name} – KNX-Heizungsaktor HZA-12")', '    (date "2026-12-12")', '    (rev "1.0")',
           '    (comment 1 "Automatisch erzeugt aus design.py – Verbindungen über Netz-Labels")', '  )',
           '  (lib_symbols']
    out += [lib_symbol(k) for k in used]
    out.append('  )')
    for t, x, y, sz in texts:
        out.append(f'  (text "{esc(t)}" (at {x:.2f} {y:.2f} 0) (effects (font (size {sz} {sz}) (thickness 0.4) bold) (justify left)) (uuid {U(B.name, "txt", t)}))')
    out += items + labels + ncs
    out.append('  (sheet_instances (path "/" (page "1")))')
    out.append(')')
    return '\n'.join(out) + '\n', syminfo, root


def link_pcb(B, syminfo):
    import pcbnew
    p = pcb_path(B.name)
    b = pcbnew.LoadBoard(p)
    for fp in b.GetFootprints():
        r = fp.GetReference()
        if r in syminfo:
            fp.SetPath(pcbnew.KIID_PATH('/' + syminfo[r]))
    b.Save(p)


if __name__ == '__main__':
    for B in (design.base_board(),):   # Front: common/controllerfront (Universal-Front)
        txt, info, root = build(B)
        open(str(board_dir(B.name) / f'{B.name}.kicad_sch'), 'w').write(txt)
        if '--link' in sys.argv:
            link_pcb(B, info)
        print(B.name, len(info), 'symbols')
