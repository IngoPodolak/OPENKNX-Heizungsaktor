"""Fertigungsdaten für JLCPCB: Gerber+Bohrdaten (ZIP), BOM und Bestückungsliste (CPL)."""
from paths import GEN, ROOT, KICAD, LIBDIR, FAB, CASE, pcb_path, board_dir
import sys, subprocess, csv, os, shutil, zipfile, collections
import design
from design import PT

OUT = str(FAB)
HAND = {'XIAO': 'Modul – von Hand löten (Seeed XIAO RP2040)',
        'NANOBCU': 'Modul NanoBCU V2 (OpenKNX) – von Hand',
        'MH': None, 'NETTIE': None}
PASSIVE = {  # gängige JLCPCB-Basic-Teile – vor Bestellung prüfen
    ('R0603', '10k'): 'C25804', ('R0603', '1k'): 'C21190', ('R0603', '6.8k'): 'C23212', ('R0603', '33R'): 'C23140',
    ('R0603', '150R'): 'C22808', ('R0603', '120R'): 'C22787', ('R0603', '1.8k'): 'C4177', ('R0603', '5.1k'): 'C23186', ('R0603', '20k'): 'C4184',
    ('R0603', '100k'): 'C25803', ('R0603', '2.2k'): 'C4190', ('R0603', '4.7k'): 'C23162', ('R0603', '47R'): 'C23182',
    ('R0603', '6.2k'): 'C4260', ('R0603', '470k'): 'C23178',
    ('R0402', '10k'): 'C25744', ('R0402', '1k'): 'C11702', ('R0402', '100k'): 'C25741', ('R0402', '4.7k'): 'C25900',
    ('R0402', '2.2k'): 'C25879', ('R0402', '470k'): 'C25790',
    ('C0402', '100nF'): 'C1525', ('C0402', '1nF'): 'C1523', ('C0603', '100nF'): 'C14663', ('C0603', '1nF'): 'C21122',
    ('C0603', '47nF'): 'C1622', ('C0805', '10uF'): 'C15850',
    # geprüft 12.12.2026 (Teileseite JLCPCB/LCSC): 200 kOhm 0603, Messwiderstand 50 mOhm 2512 2 W
    ('R0603', '200k'): 'C25811', ('R2512', '50mR 1%'): 'C160588',
    # aus der Liste der Basic-Teile, Wert in der JLC-Vorschau gegenlesen:
    ('C0603', '10nF'): 'C57112', ('C1206', '22uF'): 'C12891', ('R0402', '47R'): 'C25118', ('R0402', '33R'): 'C25105', ('R0402', '4.7R'): 'C25121',
    # Grundplatine v4.0, geprüft 25.12.2026 (JLCPCB-Teilesuche, Basic-Teile)
    ('R0603', '330R'): 'C23138', ('R0603', '3k'): 'C4211', ('R0603', '47k'): 'C25819', ('R0805', '200R 1%'): 'C17540',
}
# Drehwinkel-Korrektur KiCad -> JLCPCB (Tabelle aus JLCKicadTools, ergänzt um MSOP, QFN-56 und den 5x5,4-Elko).
# Gilt für die Oberseite; trotzdem in der JLC-Vorschau Pin 1 / Polung jedes IC prüfen.
ROT = [(r'^SOT-223', 180), (r'^SOT-23', -90), (r'^SOT-353', 180), (r'^SOT-363', 180), (r'^TSSOP-', 270),
       (r'^SSOP-', 270), (r'^SOIC-', 270), (r'^MSOP-', 270), (r'^QFN-56', 270), (r'^CP_Elec_', 180),
       (r'^R_Array_Convex_', 90), (r'^TO-252-2', 180), (r'^USB_C_Receptacle_HRO_TYPE-C-31-M-12', 180), (r'^LED_WS2812B-2020', 90)]


# Bezugspunkt: JLCPCB setzt TO-252 auf die Mitte zwischen Kühlfahne und Beinen, KiCad auf einen anderen Punkt.
# Versatz in Footprint-Koordinaten (KiCad, y nach unten), geprüft am 25.12.2026 gegen die EasyEDA-Lötflächen von
# C256458 (BT137S-600D,118, gleiches Gehäuse): Beine bei +3,42, Kühlfahne bei -3,42 -> KiCad-Mitte bei x = -1,89, Drehung +180.
MID_OFFSET = {'TO-252-2': (-1.89, 0.0)}


def rot_jlc(fpn, rot):
    import re
    for pat, add in ROT:
        if re.match(pat, fpn):
            return (rot + add) % 360
    return rot % 360
THT_HINT = ('WAGO', 'HDR', 'TR5', 'MOV', 'KNX', 'HLK', 'FUSECLIP', 'ZMCT')


def run(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout, r.stderr)
        raise SystemExit(1)


def board(B):
    pcb = pcb_path(B.name)
    d = os.path.join(OUT, B.name)
    g = os.path.join(d, 'gerber')
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(g)
    run('kicad-cli', 'pcb', 'export', 'gerbers', '-o', g + '/', '-l',
        'F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts', '--subtract-soldermask', pcb)
    run('kicad-cli', 'pcb', 'export', 'drill', '-o', g + '/', '--excellon-separate-th', '--generate-map',
        '--map-format', 'pdf', pcb)
    z = os.path.join(d, f'{B.name}_gerber_JLCPCB.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(os.listdir(g)):
            if not f.endswith('.pdf'):
                zf.write(os.path.join(g, f), f)
    pos = os.path.join(d, 'pos_kicad.csv')
    run('kicad-cli', 'pcb', 'export', 'pos', '-o', pos, '--format', 'csv', '--units', 'mm', '--side', 'both', pcb)
    P = {r['Ref']: r for r in csv.DictReader(open(pos))}
    os.remove(pos)
    # BOM grouped by part+value+lcsc
    grp = collections.OrderedDict()
    hand = []
    for c in B.comps:
        p = PT[c.part]
        if c.part == 'MH':
            continue
        lcsc = c.lcsc if c.lcsc is not None else p['lcsc']
        lcsc = lcsc or PASSIVE.get((c.part, c.val), '')
        fpn = p['fp'].split(':')[1]
        if c.part in HAND or any(c.part.startswith(h) for h in THT_HINT):
            hand.append((c.ref, c.val, p['mpn'] or p['desc'], fpn, lcsc, HAND.get(c.part) or 'THT – JLC-THT-Bestückung oder von Hand'))
            continue
        k = ('Taster' if c.part == 'SW' else c.val, fpn, lcsc, p['mpn'] or p['desc'])
        grp.setdefault(k, []).append(c.ref)
    with open(os.path.join(d, f'{B.name}_BOM_JLCPCB.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #', 'Beschreibung', 'Stückzahl'])
        for (val, fpn, lcsc, mpn), refs in grp.items():
            w.writerow([val, ','.join(refs), fpn, lcsc, mpn, len(refs)])
    with open(os.path.join(d, f'{B.name}_Handbestueckung.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Designator', 'Wert', 'Teil', 'Footprint', 'LCSC Part #', 'Hinweis'])
        for row in hand:
            w.writerow(row)
    smd = set(r for refs in grp.values() for r in refs)
    fp_of = {c.ref: PT[c.part]['fp'].split(':')[1] for c in B.comps}
    with open(os.path.join(d, f'{B.name}_CPL_JLCPCB.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
        for ref in sorted(smd, key=lambda r: (r.rstrip('0123456789'), int(''.join(ch for ch in r if ch.isdigit()) or 0))):
            r = P.get(ref)
            if not r:
                print('kein pos für', ref)
                continue
            rot = float(r['Rot'])
            px, py = float(r['PosX']), float(r['PosY'])
            if fp_of[ref] in MID_OFFSET and r['Side'] == 'top':
                import math
                dx, dy = MID_OFFSET[fp_of[ref]]
                t = math.radians(rot)
                px += dx * math.cos(t) + dy * math.sin(t)
                py -= -dx * math.sin(t) + dy * math.cos(t)
            if r['Side'] == 'top':
                rot = rot_jlc(fp_of[ref], rot)
            w.writerow([ref, f"{px:.3f}mm", f"{py:.3f}mm",
                        'Top' if r['Side'] == 'top' else 'Bottom', f"{rot:.0f}"])
    missing = sorted(set(k[2] == '' for k in grp))
    nol = [(k[0], k[3]) for k in grp if not k[2]]
    print(B.name, 'SMD-Positionen', len(smd), 'Hand/THT', len(hand), 'ohne LCSC-Nr.:', len(nol))
    return nol


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for B in (design.base_board(),):   # Front: common/controllerfront (Universal-Front)
        for v in board(B):
            print('   ', v)
        # Gegenprobe mit der Bauteil-Bibliothek von JLCPCB: Drehung und Lage, passt das Teil auf die Pads?
        hier = os.path.dirname(os.path.abspath(__file__))
        d = os.path.join(OUT, B.name)
        subprocess.run([sys.executable, os.path.join(hier, '..', 'common', 'werkzeuge', 'cpl_pruefen.py'),
                        os.path.join(hier, '..', 'leistung', f'{B.name}.kicad_pcb'),
                        os.path.join(d, f'{B.name}_BOM_JLCPCB.csv'), os.path.join(d, f'{B.name}_CPL_JLCPCB.csv')], check=True)
