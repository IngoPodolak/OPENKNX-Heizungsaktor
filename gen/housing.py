"""Erzeugt das OpenSCAD-Gehäuse (6 TE, DIN 43880) für HZA-12 v1.1 aus den Platinendaten.

Klemmenlagen, Frontbauteile usw. werden direkt aus den .kicad_pcb gelesen und zusätzlich
in gehaeuse/klemmen.json abgelegt. Aufbau nach OpenKNX-Designrichtlinie v4:
- oben (Schulter): Abgänge zu den Reihenklemmen (A1 N A2 N ...)
- unten (Schulter): Ux Ux Nx Nx | L L N N | KNX | 1-Wire
- Front (Controllerfront): 14 RGB-Lichtpunkte, 13 Taster, PROG, USB-C, BOOT/RESET
"""
from paths import CASE, pcb_path
import json
import pcbnew

W, H = 106.0, 90.0          # Gehäuse (6 TE = 106 mm breit, 90 mm hoch)
XO, YO = 2.5, 2.0           # Lage Basisplatine (101 × 86) im Gehäuse
FYO = 23.5                  # Lage Frontplatine (101 × 43): Oberkante bei y = H - FYO
ZB = 24.0                   # Unterkante Basisplatine
ZF = 50.0                   # Unterkante Frontplatine


def bx(px):
    return XO + px


def by(py):
    return H - (YO + py)


def fy(py):
    return H - (FYO + py)


def mm(v):
    return round(v / 1e6 - 30, 3)


def read(board):
    b = pcbnew.LoadBoard(str(pcb_path(board)))
    out = {}
    for f in b.GetFootprints():
        lay = pcbnew.B_Cu if f.IsFlipped() else pcbnew.F_Cu
        c = f.GetCourtyard(lay).BBox()
        pads = sorted({(mm(p.GetPosition().x), mm(p.GetPosition().y)) for p in f.Pads()})
        out[f.GetReference()] = {
            'pos': [mm(f.GetPosition().x), mm(f.GetPosition().y)],
            'bb': [mm(c.GetX()), mm(c.GetY()), mm(c.GetRight()), mm(c.GetBottom())],
            'xs': sorted({p[0] for p in pads}), 'ys': sorted({p[1] for p in pads}),
            'nets': {p.GetNumber(): p.GetNetname() for p in f.Pads()},
        }
    return out


B = read('HZA12_Base')
F = read('HZA12_Front')
json.dump({'basis': {k: B[k] for k in ('J1', 'J2', 'J3', 'J4', 'J6', 'J7', 'J5')},
           'front': {k: F[k] for k in F if k[:2] in ('SW', 'D1', 'D2', 'D3', 'D4', 'J1', 'J2', 'H1', 'H2')}},
          open(CASE / 'klemmen.json', 'w'), indent=1)

top_poles = B['J2']['xs'] + B['J3']['xs']                 # 24 Pole: A1 N A2 N ... A12 N
bot_groups = [('Ux Ux Nx Nx', B['J1']['xs']), ('L L N N', B['J4']['xs']), ('1W', B['J6']['xs'])]
bot_poles = [x for _, xs in bot_groups for x in xs]
ch_leds = [F[f'D{11 + i}']['pos'] for i in range(12)]
ch_btns = [F[f'SW{1 + i}']['pos'] for i in range(12)]
knx = B['J7']['bb']


def P(p):
    return f'[{bx(p[0]):.2f}, {fy(p[1]):.2f}]'


L = [f'''// HZA-12 Heizungsaktor v1.1 – Gehäuse 6 TE (DIN 43880), automatisch erzeugt (gen/housing.py)
// Teile: part = "oberteil" | "oberteil_schrift" | "unterteil" | "kappe" | "kappe_schrift" | "alle"
part = "alle";
$fn = 28;
W = {W}; H = {H};
ZSH = 45; ZFR = 57.5; WALL = 2; WY = 1.8;
HY0 = 22.5; HY1 = 67.5;
ZB = {ZB}; ZBT = ZB + 1.6; ZF = {ZF}; ZFT = ZF + 1.6;
top_poles = [{', '.join(f'{bx(x):.2f}' for x in top_poles)}];
bot_poles = [{', '.join(f'{bx(x):.2f}' for x in bot_poles)}];
ux_poles = [{', '.join(f'{bx(x):.2f}' for x in B['J1']['xs'])}];
ln_poles = [{', '.join(f'{bx(x):.2f}' for x in B['J4']['xs'])}];
ow_poles = [{', '.join(f'{bx(x):.2f}' for x in B['J6']['xs'])}];
knx_box = [{bx(knx[0]) + 0.6:.2f}, {by(knx[3]) + 0.6:.2f}, {bx(knx[2]) - 0.6:.2f}, {by(knx[1]) - 0.6:.2f}];
leds = [{', '.join(P(p) for p in ch_leds)}];
btns = [{', '.join(P(p) for p in ch_btns)}];
led_netz = {P(F['D31']['pos'])}; led_hand = {P(F['D32']['pos'])}; btn_hand = {P(F['SW13']['pos'])};
prog = {P(F['SW14']['pos'])}; progled = {P(F['D4']['pos'])};
usb = {P(F['J2']['pos'])}; boot = {P(F['SW15']['pos'])}; rst = {P(F['SW16']['pos'])};
front_holes = [{P(F['H1']['pos'])}, {P(F['H2']['pos'])}];
mags = [[20, 27], [W-20, 27], [20, 63], [W-20, 63]];
''']

L.append(r'''
module shell_outer() {
    cube([W, H, ZSH]);
    translate([0, HY0, 0]) cube([W, HY1 - HY0, ZFR]);
}
module shell_inner() {
    translate([WALL, WY, -1]) cube([W - 2*WALL, H - 2*WY, ZSH - WALL + 1]);
    translate([WALL, HY0 + WALL, -1]) cube([W - 2*WALL, HY1 - HY0 - 2*WALL, ZFR - WALL + 1]);
    translate([WALL, HY0 + 0.8, ZSH]) cube([W - 2*WALL, HY1 - HY0 - 1.6, ZFT + 0.3 - ZSH]);
}
module zunge(p) {          // federnde Tastenzunge (U-Schlitz) im Frontdeckel
    translate([p[0], p[1], ZFR - WALL - 1]) difference() {
        translate([-2.7, -3.0, 0]) cube([5.4, 5.6, WALL + 2]);
        translate([-2.2, -3.1, -1]) cube([4.4, 5.1, WALL + 4]);
    }
}
module oberteil() {
    difference() {
        union() {
            difference() { shell_outer(); shell_inner(); }
            for (p = front_holes) translate([p[0], p[1], ZFT]) cylinder(d = 5.5, h = ZFR - WALL - ZFT + 0.01);
            // Niederhalter Basisplatine (links/rechts an den Seitenwänden)
            for (x = [WALL - 0.01, W - WALL - 1.2]) for (y = [8, 40, 75]) translate([x, y, ZBT + 0.1]) cube([1.21, 6, ZSH - WALL - ZBT - 0.1]);
        }
        for (p = front_holes) translate([p[0], p[1], ZFT - 1]) cylinder(d = 2.2, h = 5);
        // Drahteinführungen und Hebelschlitze oben/unten
        for (x = top_poles) translate([x - 1.7, H - WY - 1, ZBT + 1.0]) cube([3.4, WY + 2, 5.0]);
        for (x = bot_poles) translate([x - 1.7, -1, ZBT + 1.0]) cube([3.4, WY + 2, 5.0]);
        for (x = top_poles) translate([x - 1.4, H - WY - 12.5 + 0.5, ZSH - WALL - 1]) cube([2.8, 12.0, WALL + 2]);
        for (x = bot_poles) translate([x - 1.4, WY + 0.5, ZSH - WALL - 1]) cube([2.8, 12.0, WALL + 2]);
        // KNX-Busklemme: von vorn steckbar, Leitung von unten
        translate([knx_box[0], knx_box[1], ZSH - WALL - 1]) cube([knx_box[2] - knx_box[0], knx_box[3] - knx_box[1], WALL + 2]);
        translate([knx_box[0], -1, ZBT + 1.0]) cube([knx_box[2] - knx_box[0], WY + 2, ZSH - WALL - ZBT]);
        // Front: 14 RGB-Lichtpunkte (12 Kanäle, NETZ, HAND)
        for (p = concat(leds, [led_netz, led_hand])) translate([p[0], p[1], ZFR - WALL - 1]) cylinder(d = 2.2, h = WALL + 2);
        // Tasten 1–12 und HAND als federnde Zungen
        for (p = concat(btns, [btn_hand])) zunge(p);
        // Servicefeld: PROG-LED, PROG-Taster (Stift), USB-C nach vorn, BOOT/RESET (Stift)
        translate([progled[0], progled[1], ZFR - WALL - 1]) cylinder(d = 2.2, h = WALL + 2);
        for (p = [prog, boot, rst]) translate([p[0], p[1], ZFR - WALL - 1]) cylinder(d = 1.8, h = WALL + 2);
        translate([usb[0], usb[1], ZFR - WALL - 1]) hull() for (s = [-1, 1]) translate([s * 3.1, 0, 0]) cylinder(d = 3.6, h = WALL + 2);
        // Stahlscheiben (Ø8×1) für die Magnetkappe
        for (m = mags) translate([m[0], m[1], ZFR - 1.0]) cylinder(d = 8.3, h = 2);
        for (x = [-1, W - WALL - 1]) for (y = [35, 55]) translate([x, y, 5.5]) rotate([0, 90, 0]) cylinder(d = 2.8, h = WALL + 2);
        // Lüftungsschlitze untere Schulter (Netzteilbereich)
        for (i = [0:4]) translate([46.5 + i * 4.5, WY + 14, ZSH - WALL - 1]) cube([2, 4, WALL + 2]);
        schrift_oberteil(2);
    }
    for (p = concat(btns, [btn_hand])) translate([p[0], p[1] + 0.3, ZFT + 2.7]) cylinder(d = 2.6, h = ZFR - WALL - ZFT - 2.7 + 0.01);
    translate([prog[0], prog[1], ZFT + 2.7]) difference() { cylinder(d = 3.4, h = ZFR - WALL - ZFT - 2.7 + 0.01); translate([0, 0, -1]) cylinder(d = 1.8, h = 20); }
}
module unterteil() {
    difference() {
        union() {
            translate([WALL + 0.15, WY + 0.15, 0]) cube([W - 2*WALL - 0.3, H - 2*WY - 0.3, 2.5]);
            for (x = [WALL + 0.15, W - WALL - 0.15 - 4]) translate([x, 30, 0]) cube([4, 30, 8.5]);
            // Auflageleisten Basisplatine (Plattenrand, keine Bauteile unten im Randstreifen)
            for (x = [WALL + 0.15, W - WALL - 0.15 - 1.3]) translate([x, WY + 2, 0]) cube([1.3, H - 2*WY - 4, ZB]);
            translate([WALL + 0.15, H - WY - 2.3, 0]) cube([W - 2*WALL - 0.3, 1.0, ZB]);
        }
        for (x = [-1, W - 2]) for (y = [35, 55]) translate([x, y, 5.5]) rotate([0, 90, 0]) cylinder(d = 2.2, h = 8);
        for (x = [14, W - 14]) translate([x, H/2, -0.01]) { cylinder(d = 3.8, h = 3); translate([0, 0, 1.0]) cylinder(d1 = 3.8, d2 = 7.5, h = 1.52); }
        translate([W/2 - 9, WY + 6, -1]) difference() {
            cube([18, H/2 - 17.5 - WY - 6 + 3, 5]);
            translate([0.8, -1, -1]) cube([16.4, H/2 - 17.5 - WY - 6 + 3 - 0.8 + 1, 7]);
        }
    }
    translate([10, H/2 + 17.5, -2.6]) cube([W - 20, 3, 2.61]);
    translate([10, H/2 + 17.5 - 1.6, -2.6]) cube([W - 20, 1.7, 1.0]);
    translate([W/2 - 8.2, H/2 - 17.5 - 3, -2.6]) cube([16.4, 3, 2.61]);
    translate([W/2 - 8.2, H/2 - 17.5 - 0.1, -2.6]) cube([16.4, 1.7, 1.0]);
}
// Beschriftung: ausgespart und als eigener Körper (weiß) exportiert -> Zweifarbdruck schwarz/weiß
TD = 0.6;
FONT = "Liberation Sans:style=Bold";
module t(p, s, sz, h, z, ha = "center") translate([p[0], p[1], z - TD]) linear_extrude(h) text(s, size = sz, halign = ha, valign = "center", font = FONT);
module schrift_oberteil(h) {
    // oben: Kanalnummer über jedem Paar (A = Abgang, N = Neutralleiter)
    for (k = [0:11]) t([(top_poles[2*k] + top_poles[2*k + 1]) / 2, HY1 + 4.0], str(k + 1), 2.6, h, ZSH);
    for (k = [0:23]) t([top_poles[k], HY1 + 1.6], k % 2 == 0 ? "A" : "N", 1.5, h, ZSH);
    // unten: Anschlussbezeichnungen
    for (i = [0:3]) t([ux_poles[i], WY + 14.2], i < 2 ? "Ux" : "Nx", 1.8, h, ZSH);
    for (i = [0:3]) t([ln_poles[i], WY + 14.2], i < 2 ? "L" : "N", 2.2, h, ZSH);
    for (i = [0:2]) t([ow_poles[i], WY + 14.2], ["GND", "DQ", "3V3"][i], 1.3, h, ZSH);
    t([(ow_poles[0] + ow_poles[2]) / 2, WY + 18.3], "1-Wire", 1.8, h, ZSH);
    t([(knx_box[0] + knx_box[2]) / 2, knx_box[3] + 1.8], "KNX", 2.2, h, ZSH);
    t([(ux_poles[0] + ux_poles[3]) / 2, WY + 18.3], "Stellantriebe", 1.6, h, ZSH);
    t([(ln_poles[0] + ln_poles[3]) / 2, WY + 18.3], "230 V", 1.8, h, ZSH);
}
module schrift_kappe(h) {
    T = 3.0; Z = ZFR + T;
    for (i = [0:11]) t([leds[i][0], leds[i][1] + 3.4], str(i + 1), 2.6, h, Z);
    t([led_netz[0], led_netz[1] + 3.0], "NETZ", 1.6, h, Z);
    t([btn_hand[0], btn_hand[1] - 4.3], "HAND", 1.6, h, Z);
    t([progled[0], progled[1] + 3.0], "PROG", 1.6, h, Z);
    t([boot[0], boot[1] - 2.3], "BOOT", 1.2, h, Z);
    t([rst[0], rst[1] - 2.3], "RST", 1.2, h, Z);
    t([17.5, HY1 - 4.5], "OpenKNX", 3.0, h, Z, "left");
    t([90.5, HY1 - 4.5], "HZA-12  HEIZUNGSAKTOR 12-FACH", 1.9, h, Z, "right");
    t([88.5, HY0 + 3.0], "KNX  ·  Stellantriebe 24-230 V AC/DC", 1.8, h, Z, "right");
}
module kappe() {
    T = 3.0;
    difference() {
        translate([0, HY0, ZFR]) cube([W, HY1 - HY0, T]);
        for (p = concat(btns, [btn_hand])) translate([p[0] - 2.9, p[1] - 3.1, ZFR - 1]) cube([5.8, 5.8, T + 2]);
        for (p = concat(leds, [led_netz, led_hand, progled])) translate([p[0], p[1], ZFR - 1]) cylinder(d = 3.0, h = T + 2);
        for (p = [prog, boot, rst]) translate([p[0], p[1], ZFR - 1]) cylinder(d = 2.5, h = T + 2);
        translate([usb[0], usb[1], ZFR - 1]) hull() for (s = [-1, 1]) translate([s * 3.6, 0, 0]) cylinder(d = 4.6, h = T + 2);
        for (m = mags) translate([m[0], m[1], ZFR - 0.01]) cylinder(d = 6.3, h = 2.2);
        schrift_kappe(2);
    }
}
if (part == "oberteil") oberteil();
else if (part == "oberteil_schrift") schrift_oberteil(TD);
else if (part == "kappe_schrift") schrift_kappe(TD);
else if (part == "unterteil") unterteil();
else if (part == "kappe") kappe();
else { color([0.08,0.08,0.08]) { oberteil(); unterteil(); kappe(); } color("white") { schrift_oberteil(TD); schrift_kappe(TD); } }
''')
open(CASE / 'HZA12_Gehaeuse.scad', 'w').write('\n'.join(L))
print('ok')
