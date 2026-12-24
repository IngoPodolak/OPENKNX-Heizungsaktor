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


def tssop8_sot505_2():
    """TSSOP-8, Körper 3 x 3 mm, Raster 0,65 mm, Gehäuse Nexperia SOT505-2 (Kennung DP), z. B. 74LVC1G123DP.
    Nicht der KiCad-Footprint TSSOP-8_3x3mm (der gilt für SOT505-1 mit 4,9 mm Spannweite): SOT505-2 hat nur
    HE = 3,9..4,1 mm, Lp = 0,35..0,7 mm, bp = 0,22..0,38 mm (Datenblatt 74LVC1G123, Gehäusezeichnung SOT505-2).
    Pads 1,15 x 0,40 mm bei x = +-1,875 mm (1,30..2,45 mm): 0,4 mm Zehe vor der Anschlussspitze (2,05 mm),
    Ferse auch beim längsten Fuss (ab 1,30 mm) noch auf dem Pad; passt zur Lötfläche der JLCPCB-Bibliothek (C513291).
    Pin 1 oben links, 1-4 links von oben nach unten, 5-8 rechts von unten nach oben."""
    name = 'TSSOP-8_3x3mm_P0.65mm_SOT505-2'
    pads = []
    for i in range(4):
        y = -0.975 + 0.65 * i
        pads.append(f'  (pad "{i + 1}" smd rect (at -1.875 {y:.3f}) (size 1.15 0.4) (layers "F.Cu" "F.Paste" "F.Mask"))')
        pads.append(f'  (pad "{8 - i}" smd rect (at 1.875 {y:.3f}) (size 1.15 0.4) (layers "F.Cu" "F.Paste" "F.Mask"))')
    t = f'''(footprint "{name}" (version 20221018) (generator hza)
  (layer "F.Cu")
  (descr "TSSOP-8 3x3mm P0.65mm, Nexperia SOT505-2 (DP), HE 4.0 mm")
  (tags "TSSOP SOT505-2 DP")
  (attr smd)
  (fp_text reference "REF**" (at 0 -2.4) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))
  (fp_text value "{name}" (at 0 2.4) (layer "F.Fab") (effects (font (size 0.6 0.6) (thickness 0.1))))
  (fp_rect (start -1.5 -1.5) (end 1.5 1.5) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))
  (fp_line (start -1.5 -1.0) (end -1.0 -1.5) (stroke (width 0.1) (type solid)) (layer "F.Fab"))
  (fp_line (start -1.0 -1.62) (end 1.0 -1.62) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_line (start -1.0 1.62) (end 1.0 1.62) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))
  (fp_circle (center -2.35 -1.55) (end -2.25 -1.55) (stroke (width 0.2) (type solid)) (fill solid) (layer "F.SilkS"))
  (fp_rect (start -2.7 -1.75) (end 2.7 1.75) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
{chr(10).join(pads)}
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
    for f in (sot223_hv, knx_conn, fuse2410, soic16w_8mm, tssop8_sot505_2):
        nm, txt = f()
        open(os.path.join(LIB, nm + '.kicad_mod'), 'w').write(txt)
    return names


if __name__ == '__main__':
    print(write_all())
