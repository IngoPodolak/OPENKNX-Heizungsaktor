"""Custom footprints for the HZA (Heizungsaktor) project."""
from paths import GEN, ROOT, KICAD, LIBDIR, FAB, CASE, pcb_path, board_dir
import os, uuid, re

LIB = str(LIBDIR)


def _u():
    return str(uuid.uuid4())


def wago2601(n):
    """WAGO 2601-11xx, lever, 0 deg conductor entry (parallel to PCB), pitch 3.5 mm.
    Origin = pole 1 on the conductor entry face (board edge). Pins go into +Y.
    NOTE: pin-row offsets (6.0/11.0 mm) are an assumption -> verify with WAGO drawing."""
    name = f'WAGO_2601-11{n:02d}_1x{n:02d}_P3.50mm_Lever'
    w0, w1 = -2.5, 3.5 * (n - 1) + 2.5
    lines = [f'(footprint "{name}" (version 20221018) (generator hza)',
             '  (layer "F.Cu")',
             f'  (descr "WAGO 2601-11{n:02d} PCB terminal block, lever, 1.5mm2, P3.5mm, 0deg entry. Pin offsets ASSUMED - verify")',
             '  (tags "WAGO 2601 lever terminal")',
             '  (attr through_hole)',
             f'  (fp_text reference "REF**" (at {w1/2-1.25:.2f} 18.2) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
             f'  (fp_text value "{name}" (at {w1/2-1.25:.2f} 8.5) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))',
             f'  (fp_rect (start {w0} 0) (end {w1} 16.58) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS"))',
             f'  (fp_rect (start {w0} 0) (end {w1} 16.58) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))',
             f'  (fp_rect (start {w0+0.05} -0.25) (end {w1-0.05} 16.83) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
             f'  (fp_poly (pts (xy -0.8 -0.2) (xy 0.8 -0.2) (xy 0 1.2)) (stroke (width 0.1) (type solid)) (fill solid) (layer "F.SilkS"))',
             ]
    for i in range(n):
        x = 3.5 * i
        for y in (6.0, 11.0):
            shape = 'rect' if (i == 0 and y == 6.0) else 'circle'
            lines.append(f'  (pad "{i+1}" thru_hole {shape} (at {x:.2f} {y:.2f}) (size 1.9 1.9) (drill 1.2) (layers "*.Cu" "*.Mask"))')
    lines.append(')')
    return name, '\n'.join(lines) + '\n'


def sot223_hv():
    src = open('/usr/share/kicad/footprints/Package_TO_SOT_SMD.pretty/SOT-223-3_TabPin2.kicad_mod').read()
    # drop the small middle drain lead (Infineon CoolMOS SOT-223: clipped centre lead -> creepage)
    out = []
    for ln in src.splitlines():
        if re.search(r'\(pad "2" smd roundrect \(at -3.15 0\)', ln):
            continue
        out.append(ln)
    txt = '\n'.join(out)
    txt = txt.replace('(footprint "SOT-223-3_TabPin2"', '(footprint "SOT-223-3_TabPin2_HV"')
    return 'SOT-223-3_TabPin2_HV', txt + '\n'


def knx_conn():
    # Original aus der OpenKNX-KiCad-Lib (github.com/OpenKNX), falls daneben ausgecheckt; sonst vorhandene Kopie
    p = ROOT.parent / 'OpenKNX-KiCad-Lib' / 'OpenKNX.pretty' / 'KNX_Connector.kicad_mod'
    if not p.exists():
        p = LIBDIR / 'KNX_Connector.kicad_mod'
    src = open(p).read()
    return 'KNX_Connector', src


def soic16w_8mm():
    """SOIC-16W (DW) für Isolatoren: Pads innen gekürzt, damit auf der Platine 8,0 mm zwischen den Padreihen
    bleiben (Standard-Footprint: 7,25 mm). Aussenkante der Pads unverändert."""
    import re
    name = 'SOIC-16W_7.5x10.3mm_P1.27mm_8mm'
    src = open('/usr/share/kicad/footprints/Package_SO.pretty/SOIC-16W_7.5x10.3mm_P1.27mm.kicad_mod').read()
    src = src.replace('"SOIC-16W_7.5x10.3mm_P1.27mm"', f'"{name}"', 1)
    src, n = re.subn(r'\(at (-?)4\.65 (-?[0-9.]+)\) \(size 2\.05 0\.6\)', r'(at \g<1>4.8375 \2) (size 1.675 0.6)', src)
    assert n == 16, n
    return name, src


def fuse2410():
    name='Fuse_2410_6125Metric'
    t=f'''(footprint "{name}" (version 20221018) (generator hza)
  (layer "F.Cu")
  (descr "SMD Sicherung 2410 (6,1x2,5mm), 250 V AC, z.B. JDT JFC2410-0500TS")
  (attr smd)
  (fp_text reference "REF**" (at 0 -2.2) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
  (fp_text value "{name}" (at 0 2.2) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
  (fp_rect (start -3.05 -1.25) (end 3.05 1.25) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))
  (fp_rect (start -4.0 -1.75) (end 4.0 1.75) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
  (fp_line (start -1.6 -1.4) (end 1.6 -1.4) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_line (start -1.6 1.4) (end 1.6 1.4) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (pad "1" smd roundrect (at -2.85 0) (size 1.8 2.8) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.15))
  (pad "2" smd roundrect (at 2.85 0) (size 1.8 2.8) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.15))
)
'''
    return name, t


def wago2604(n):
    """WAGO 2604-11xx Hebelklemme 4 mm², Raster 5 mm, 4 kV (wie im Schaltaktor, gen/gen_fp.py dort).
    Je Pol 2 Lötstifte im Abstand 8,2 mm. Ursprung = Pol 1, hinterer Stift; Leitereinführung bei +y.
    Gehäuse: 2,7 mm links von Pol 1, 4,7 mm rechts vom letzten Pol, 2,9 mm hinten, bis 13,4 mm vorn (Hebel offen 16,3).
    Bohrung 1,4 mm: Stift 0,8 x 1,0 mm, WAGO empfiehlt 1,3 (+0,1) mm, JLCPCB bohrt +0,13/-0,08 mm."""
    name = f'WAGO_2604-11{n:02d}_1x{n:02d}_P5.00mm_Lever'
    x1 = 5.0 * (n - 1) + 4.7
    L = [f'(footprint "{name}" (version 20221018) (generator hza)', '  (layer "F.Cu")',
         f'  (descr "WAGO 2604-11{n:02d} Leiterplattenklemme Hebel 4 mm2 RM 5, {n}-polig, 4 kV/320 V")',
         '  (tags "WAGO 2604 Hebelklemme")', '  (attr through_hole)',
         f'  (fp_text reference "REF**" (at {x1/2:.2f} -4.2) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
         f'  (fp_text value "{name}" (at {x1/2:.2f} 6) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))',
         f'  (fp_rect (start -2.7 -2.9) (end {x1:.2f} 13.4) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS"))',
         f'  (fp_rect (start -2.7 -2.9) (end {x1:.2f} 13.4) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))',
         f'  (fp_rect (start -2.95 -3.15) (end {x1+0.25:.2f} 13.65) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
         '  (fp_poly (pts (xy -0.8 -3.6) (xy 0.8 -3.6) (xy 0 -2.9)) (stroke (width 0.1) (type solid)) (fill solid) (layer "F.SilkS"))']
    for i in range(n):
        for y in (0.0, 8.2):
            sh = 'rect' if (i == 0 and y == 0.0) else 'circle'
            L.append(f'  (pad "{i+1}" thru_hole {sh} (at {5.0*i:.2f} {y:.2f}) (size 2.4 2.4) (drill 1.4) (layers "*.Cu" "*.Mask"))')
    L.append(')')
    return name, '\n'.join(L) + '\n'


def fuseclip_100():
    """Ein Sicherungshalter-Clip Littelfuse 100 (01000056Z) für Feinsicherungen 5 x 20 mm, 2 Stifte im Abstand 4,6 mm.
    Zwei Clips im Abstand 15,9 mm (innen) bzw. 20,5 mm (außen) halten eine Sicherung (KiCad: Fuseholder_Clip-5x20mm_Littelfuse_100)."""
    name = 'Fuseclip_Littelfuse_100_5x20mm'
    t = f'''(footprint "{name}" (version 20221018) (generator hza)
  (layer "F.Cu")
  (descr "Littelfuse 01000056Z Sicherungsclip 5x20 mm, Stifte 4,6 mm, Bohrung 1,3 mm")
  (attr through_hole)
  (fp_text reference "REF**" (at 2.3 -4) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
  (fp_text value "{name}" (at 2.3 4) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))
  (fp_rect (start -1.0 -3.0) (end 5.6 3.0) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS"))
  (fp_rect (start -1.25 -3.25) (end 5.85 3.25) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
  (pad "1" thru_hole circle (at 0 0) (size 2.3 2.3) (drill 1.3) (layers "*.Cu" "*.Mask"))
  (pad "1" thru_hole circle (at 4.6 0) (size 2.3 2.3) (drill 1.3) (layers "*.Cu" "*.Mask"))
)
'''
    return name, t


def moc306x():
    """Optotriac MOC3063S (Everlight, Fuß-Form S, Lötflächen nach JLCPCB/EasyEDA C77950: 1,42 x 2,6 mm bei y = ±4,38).
    Pins 1-3 (LED) unten, 4-6 (Triac) oben. Zwischen den Reihen ein gefräster Schlitz 1,0 x 9,0 mm:
    Luftstrecke Pad-Pad 6,16 mm, Kriechweg um den Schlitz herum über 7 mm (verstärkte Isolierung 230 V)."""
    name = 'MOC306x_SMD-6_W10.2mm_Schlitz'
    pads = ''
    for num, x, y in (('1', -2.54, 4.38), ('2', 0, 4.38), ('3', 2.54, 4.38), ('6', -2.54, -4.38), ('5', 0, -4.38), ('4', 2.54, -4.38)):
        pads += f'  (pad "{num}" smd rect (at {x} {y}) (size 1.42 2.6) (layers "F.Cu" "F.Paste" "F.Mask"))\n'
    t = f'''(footprint "{name}" (version 20221018) (generator hza)
  (layer "F.Cu")
  (descr "Optotriac MOC3063S-TA1 SMD-6, Reihenabstand 8,76 mm, Schlitz zwischen den Reihen")
  (attr smd)
  (fp_text reference "REF**" (at 4.6 0 90) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))
  (fp_text value "{name}" (at 0 0) (layer "F.Fab") (effects (font (size 0.6 0.6) (thickness 0.1))))
  (fp_rect (start -3.65 -2.85) (end 3.65 2.85) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))
  (fp_line (start -3.75 -2.95) (end 3.75 -2.95) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_line (start -3.75 2.95) (end 3.75 2.95) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_circle (center -2.54 6.2) (end -2.24 6.2) (stroke (width 0.12) (type solid)) (fill solid) (layer "F.SilkS"))
  (fp_rect (start -4.8 -5.9) (end 4.8 5.9) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
{pads}  (pad "" np_thru_hole oval (at 0 0) (size 9.0 1.0) (drill oval 9.0 1.0) (layers "*.Cu" "*.Mask"))
)
'''
    return name, t


def zmct103c():
    """Stromwandler ZMCT103C (1000:1, 5 A, 4,5 kV), Körper 18,2 x 10,2 mm, Höhe 19,2 mm, Sekundärstifte bei x = ±5,9 mm
    (JLCPCB/EasyEDA C94571). Primär: isolierter Draht (1,5 mm², H07V-K) von Hand durch das Loch, beide Enden in die
    Lötaugen P1/P2 vor und hinter dem Wandler (y = ±11,0 mm). Abstand Lötauge P zu Sekundärstift ≥ 10 mm, dazwischen Platz für die Sekundärleitung."""
    name = 'ZMCT103C_Primaerdraht'
    t = f'''(footprint "{name}" (version 20221018) (generator hza)
  (layer "F.Cu")
  (descr "ZMCT103C Stromwandler 5A/5mA mit Lötaugen für den Primärdraht (von Hand)")
  (attr through_hole)
  (fp_text reference "REF**" (at 0 -6.2) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
  (fp_text value "{name}" (at 0 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))
  (fp_rect (start -9.1 -5.1) (end 9.1 5.1) (stroke (width 0.12) (type solid)) (fill none) (layer "F.SilkS"))
  (fp_rect (start -9.1 -5.1) (end 9.1 5.1) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))
  (fp_line (start 0 -5.1) (end 0 -9.6) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_line (start 0 5.1) (end 0 9.6) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_rect (start -9.35 -12.5) (end 9.35 12.5) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
  (pad "1" thru_hole circle (at -5.9 0) (size 2.1 2.1) (drill 1.3) (layers "*.Cu" "*.Mask"))
  (pad "2" thru_hole circle (at 5.9 0) (size 2.1 2.1) (drill 1.3) (layers "*.Cu" "*.Mask"))
  (pad "P1" thru_hole circle (at 0 -11.0) (size 2.5 2.5) (drill 1.6) (layers "*.Cu" "*.Mask"))
  (pad "P2" thru_hole circle (at 0 11.0) (size 2.5 2.5) (drill 1.6) (layers "*.Cu" "*.Mask"))
)
'''
    return name, t


def write_all():
    os.makedirs(LIB, exist_ok=True)
    names = {}
    for n in (2, 3, 4, 12):
        nm, txt = wago2601(n)
        open(os.path.join(LIB, nm + '.kicad_mod'), 'w').write(txt)
        names[n] = nm
    for n in (4, 8):
        nm, txt = wago2604(n)
        open(os.path.join(LIB, nm + '.kicad_mod'), 'w').write(txt)
    for f in (sot223_hv, knx_conn, fuse2410, soic16w_8mm, fuseclip_100, moc306x, zmct103c):
        nm, txt = f()
        open(os.path.join(LIB, nm + '.kicad_mod'), 'w').write(txt)
    return names


if __name__ == '__main__':
    print(write_all())
