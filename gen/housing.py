"""Erzeugt das OpenSCAD-Gehäuse (6 TE, DIN 43880) für HZA-12 v1.1 aus den Platinendaten.

Klemmenlagen, Frontbauteile usw. werden direkt aus den .kicad_pcb gelesen und zusätzlich
in gehaeuse/klemmen.json abgelegt. Aufbau nach OpenKNX-Designrichtlinie v4:
- oben (Schulter): Abgänge zu den Reihenklemmen (A1 N A2 N ...)
- unten (Schulter): 1-Wire | KNX | L L N N | Nx Nx Ux Ux  (v1.2: KNX-Insel links, X1 direkt gesteckt)
- Front (Controllerfront): 14 RGB-Lichtpunkte, 13 Taster, PROG, USB-C, BOOT/RESET
"""
from paths import CASE, pcb_path, ROOT
import json
import pcbnew

W, H = 106.0, 90.0          # Gehäuse (6 TE = 106 mm breit, 90 mm hoch)
XO, YO = 2.5, 2.0           # Lage Basisplatine (101 × 86) im Gehäuse
FYO = 30.0                  # Lage Universal-Frontplatine (101 × 36): Oberkante bei y = H - FYO (Basis-y 28, X1 direkt gesteckt)
STACK = 24.0                # Stapelabstand Basis -> Controllerfront (seit 14.12.2026, vorher 22)
ZB = 22.0                   # Unterkante Basisplatine (wie LED-Dimmer: Basis 22, Schulter 44, Stapelabstand 24, Front 60,8)
ZF = ZB + 1.6 + STACK       # Unterkante Frontplatine


def bx(px):
    return XO + px


def by(py):
    return H - (YO + py)


def fy(py):
    return H - (FYO + py)


def read(board, path=None, org=30.0):
    mm = lambda v: round(v / 1e6 - org, 3)
    b = pcbnew.LoadBoard(str(path or pcb_path(board)))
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
F = read('front', str(ROOT / 'common' / 'controllerfront' / 'kicad' / 'front' / 'front.kicad_pcb'), 0.0)
# Universal-Front: LED1 NETZ, LED2 HAND, LED3..14 Kanal 1..12; SW5..16 Kanal 1..12, SW4 HAND, SW3 PROG, SW1 BOOT, SW2 RESET, D3 PROG-LED
json.dump({'basis': {k: B[k] for k in ('J1', 'J2', 'J3', 'J4', 'J6', 'J7', 'J5')},
           'front': {k: F[k] for k in F if k[:2] in ('SW', 'LE', 'D3', 'J1', 'J2', 'H1', 'H2')}},
          open(CASE / 'klemmen.json', 'w'), indent=1)

top_poles = B['J2']['xs'] + B['J3']['xs']                 # 24 Pole: A1 N A2 N ... A12 N
bot_groups = [('Ux Ux Nx Nx', B['J1']['xs']), ('L L N N', B['J4']['xs']), ('1W', B['J6']['xs'])]
bot_poles = [x for _, xs in bot_groups for x in xs]
ch_leds = [F[f'LED{3 + i}']['pos'] for i in range(12)]
ch_btns = [F[f'SW{5 + i}']['pos'] for i in range(12)]
knx = B['J7']['bb']


def P(p):
    return f'[{bx(p[0]):.2f}, {fy(p[1]):.2f}]'


L = [f'''// HZA-12 Heizungsaktor v1.2 – Gehäuse 6 TE (DIN 43880), automatisch erzeugt (gen/housing.py)
// Teile: part = "oberteil" | "unterteil" | "kappe" | "kappe_schrift" | "tasten" | "blende_unten" | "blende_oben" | "blende_schrift" | "alle"
// Vorschau: "vorschau_offen" | "schnitt_klemme" | "schnitt_taste" | "tastenkappe"
part = "alle";
$fn = 28;
W = {W}; H = {H}; XO = {XO}; YO = {YO}; FYO = {FYO};
ZSH = 44; ZFR = 57.8; WALL = 2; WY = 1.8;   // Kappe 3 mm -> Frontfläche 60,8 wie beim Dimmer
HY0 = 22.5; HY1 = 67.5;
ZB = {ZB}; ZBT = ZB + 1.6; ZF = {ZF}; ZFT = ZF + 1.6;
BAY_Z = ZBT + 3.4;          // Klemmenschächte: Wand nur bis knapp über die Platine, darüber alles offen
top_poles = [{', '.join(f'{bx(x):.2f}' for x in top_poles)}];
bot_poles = [{', '.join(f'{bx(x):.2f}' for x in bot_poles)}];
ux_poles = [{', '.join(f'{bx(x):.2f}' for x in B['J1']['xs'])}];
ln_poles = [{', '.join(f'{bx(x):.2f}' for x in B['J4']['xs'])}];
ow_poles = [{', '.join(f'{bx(x):.2f}' for x in B['J6']['xs'])}];
ps_box = [{bx(B['PS1']['bb'][0]):.2f}, {by(B['PS1']['bb'][3]):.2f}, {bx(B['PS1']['bb'][2]):.2f}, {by(B['PS1']['bb'][1]):.2f}];
knx_box = [{bx(knx[0]) + 0.6:.2f}, {by(knx[3]) + 0.6:.2f}, {bx(knx[2]) - 0.6:.2f}, {by(knx[1]) - 0.6:.2f}];
leds = [{', '.join(P(p) for p in ch_leds)}];
btns = [{', '.join(P(p) for p in ch_btns)}];
led_netz = {P(F['LED1']['pos'])}; led_hand = {P(F['LED2']['pos'])}; btn_hand = {P(F['SW4']['pos'])};
prog = {P(F['SW3']['pos'])}; progled = {P(F['D3']['pos'])};
usb = {P(F['J2']['pos'])}; boot = {P(F['SW1']['pos'])}; rst = {P(F['SW2']['pos'])};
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
// Klemmenfenster: ganze WAGO-Leiste frei (Körper 16,6 mm tief), 0,8 mm Luft ringsum
KT = 16.6; KL = 0.3;
module fenster(xs, unten) {
    x0 = min(xs) - 1.75 - KL; x1 = max(xs) + 1.75 + KL;
    y0 = unten ? WY - 0.01 : H - YO - KT - KL;
    y1 = unten ? YO + KT + KL : H - WY + 0.01;
    translate([x0, y0, ZBT + 1]) cube([x1 - x0, y1 - y0, ZSH]);
}
module klemmenfenster() {
    fenster(top_poles, false);
    fenster(ux_poles, true); fenster(ln_poles, true); fenster(ow_poles, true);
}
// Tasten: einzelne Tastenkappen, im Frontdeckel geführt, drücken direkt auf den SMD-Taster (keine Federzungen)
SWH = 1.5;                  // Höhe Taster über Frontplatine (TS-1187A, 5,1 × 5,1 × 1,5 mm)
KC = 4.4;                   // Kappe sichtbar (rund, Ø)
KG = 4.8;                   // Führung im Frontdeckel (Ø)
KK = 5.4;                   // Fenster in der Magnetkappe (Ø)
module tastenkappe() {      // gedruckt kopfüber, Kragen hält sie im Deckel
    z0 = ZFT + SWH + 0.2;                       // Stößel-Unterkante (0,2 mm Luft)
    translate([0, 0, z0]) cylinder(d = 2.4, h = ZFR - WALL - 1.0 - z0 + 0.01);
    translate([0, 0, ZFR - WALL - 1.0]) cylinder(d = 6.0, h = 1.0, $fn = 48);              // Kragen unter dem Deckel
    translate([0, 0, ZFR - WALL]) cylinder(d = KC, h = WALL + 3.0 + 0.4 - 0.4, $fn = 48);   // ragt 0,4 mm über die Kappe
    translate([0, 0, ZFR + 3.0]) cylinder(d1 = KC, d2 = KC - 0.8, h = 0.4, $fn = 48);      // Fase oben
}
// Klemmenblende: eigenes Druckteil (flach gedruckt), deckt die Basis ab – nur Klemmen und KNX-Stecker schauen heraus
KZ = ZBT + 16.35 + 0.1;     // Oberkante Blende = Oberkante WAGO-Klemmen
BT = 1.6;                   // Blendenstärke
module blende_umriss(unten) {
    y0 = unten ? 0 : HY1 + 0.2;          // liegt außen auf der Stirnwand auf
    y1 = unten ? HY0 - 0.2 : H;
    translate([WALL + 0.2, y0, KZ - BT]) cube([W - 2*WALL - 0.4, y1 - y0, BT]);
}
module blende(unten) {
    difference() {
        blende_umriss(unten);
        if (unten) { fenster(ux_poles, true); fenster(ln_poles, true); fenster(ow_poles, true); knx_mulde(); }
        else fenster(top_poles, false);
        schrift_blende(unten, 2);
    }
}
// Auflage für die Blende: Leisten an Seitenwänden, Außenwand und Schürze
module blende_auflage() {
    for (u = [true, false]) {
        y0 = u ? WY : HY1; y1 = u ? HY0 : H - WY;
        for (x = [WALL - 0.01, W - WALL - 1.2]) translate([x, y0, KZ - BT - 2]) cube([1.21, y1 - y0, 2]);
        translate([WALL, u ? WY - 0.01 : H - WY - 1.2, KZ - BT - 2]) cube([W - 2*WALL, 1.21, 2]);
    }
}
module knx_mulde() {        // Tasche für den KNX-Busklemmenstecker mit zwei Griffmulden
    m = 0.4;
    translate([knx_box[0] - m, knx_box[1] - m, ZBT + 1]) cube([knx_box[2] - knx_box[0] + 2*m, knx_box[3] - knx_box[1] + 2*m, ZSH]);
    translate([knx_box[2] + m, (knx_box[1] + knx_box[3]) / 2, KZ - 8]) scale([1, 1.8, 1]) cylinder(r = 3.0, h = 10);   // Griffmulde rechts (links sitzt die 1-Wire-Klemme)
}
module oberteil() {
    difference() {
        union() {
            difference() { shell_outer(); shell_inner(); }
            for (p = front_holes) translate([p[0], p[1], ZFT]) cylinder(d = 5.5, h = ZFR - WALL - ZFT + 0.01);
            blende_auflage();
            // Schürze unter dem Frontteil (versteift das Oberteil zwischen den Klemmenschächten)
            for (y = [HY0, HY1 - WALL]) translate([WALL - 0.01, y, KZ - BT - 2]) cube([W - 2*WALL + 0.02, WALL, ZSH - (KZ - BT - 2) + 0.01]);
            // Niederhalter Basisplatine (links/rechts an den Seitenwänden)
            for (x = [WALL - 0.01, W - WALL - 1.2]) for (y = [8, 40, 75]) translate([x, y, ZBT + 0.1]) cube([1.21, 6, ZSH - WALL - ZBT - 0.1]);
        }
        for (p = front_holes) translate([p[0], p[1], ZFT - 1]) cylinder(d = 2.2, h = 5);
        // Klemmenschächte oben und unten: über die ganze Breite offen ab BAY_Z (Seitenwände bleiben).
        // Hebel frei schwenkbar, Leiter von außen einführbar, KNX-Stecker frei zugänglich.
        // Außenwand bleibt bis unter die Klemmenblende stehen, mit Leitereinführungen je Klemmenleiste
        translate([WALL, WY, BAY_Z]) cube([W - 2*WALL, HY0 - WY, 40]);
        translate([WALL, HY1, BAY_Z]) cube([W - 2*WALL, H - WY - HY1, 40]);
        translate([-1, -1, KZ]) cube([W + 2, HY0 + 1, 40]);            // Seitenwände im Klemmenbereich nur bis zur Blende
        translate([-1, HY1, KZ]) cube([W + 2, H - HY1 + 1, 40]);
        translate([-1, -1, KZ - BT]) cube([W + 2, WY + 1.01, 40]);
        translate([-1, H - WY - 0.01, KZ - BT]) cube([W + 2, WY + 1.01, 40]);
        for (xs = [ux_poles, ln_poles, ow_poles]) translate([min(xs) - 2.2, -1, ZBT + 1]) cube([max(xs) - min(xs) + 4.4, WY + 2, 9]);
        translate([min(top_poles) - 2.2, H - WY - 1, ZBT + 1]) cube([max(top_poles) - min(top_poles) + 4.4, WY + 2, 9]);
        translate([knx_box[0], -1, ZBT + 1]) cube([knx_box[2] - knx_box[0], WY + 2, 9]);
        // Front: 14 RGB-Lichtpunkte (12 Kanäle, NETZ, HAND)
        for (p = concat(leds, [led_netz, led_hand])) translate([p[0], p[1], ZFR - WALL - 1]) cylinder(d = 2.2, h = WALL + 2);
        // Tasten 1–12 und HAND als federnde Zungen
        for (p = concat(btns, [btn_hand])) translate([p[0], p[1], ZFR - WALL - 1]) cylinder(d = KG, h = WALL + 2, $fn = 48);
        // Servicefeld: PROG-LED, PROG-Taster (Stift), USB-C nach vorn, BOOT/RESET (Stift)
        translate([progled[0], progled[1], ZFR - WALL - 1]) cylinder(d = 2.2, h = WALL + 2);
        for (p = [prog, boot, rst]) translate([p[0], p[1], ZFR - WALL - 1]) cylinder(d = 1.8, h = WALL + 2);
        translate([usb[0], usb[1], ZFR - WALL - 1]) hull() for (s = [-1, 1]) translate([s * 3.1, 0, 0]) cylinder(d = 3.6, h = WALL + 2);
        // Stahlscheiben (Ø8×1) für die Magnetkappe
        for (m = mags) translate([m[0], m[1], ZFR - 1.0]) cylinder(d = 8.3, h = 2);
        for (x = [-1, W - WALL - 1]) for (y = [35, 55]) translate([x, y, 5.5]) rotate([0, 90, 0]) cylinder(d = 2.8, h = WALL + 2);
    }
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
        // Tasche im Boden unter dem Netzteil HLK-2M05 (19 mm hoch, hängt unter der Basis): 1 mm mehr Luft
        translate([ps_box[0] - 1, ps_box[1] - 1, 1.5]) cube([ps_box[2] - ps_box[0] + 2, ps_box[3] - ps_box[1] + 2, 5]);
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
    // oben: Kanalnummer über jedem Paar, links Abgang A, rechts N
    for (k = [0:11]) t([(top_poles[2*k] + top_poles[2*k + 1]) / 2, HY1 + 1.6], str(k + 1), 2.0, h, ZSH);
    t([3.2, 82], "A  Abgang", 1.4, h, ZSH, "left");
    t([3.2, 79], "N  Neutral", 1.4, h, ZSH, "left");
    t([3.2, 76], "je Kanal", 1.4, h, ZSH, "left");
    // unten: Anschlussbezeichnungen zwischen Klemmenfenster und Front
    yl = YO + KT + KL + 1.5;
    for (i = [0:3]) t([ux_poles[i], yl], i < 2 ? "Nx" : "Ux", 1.6, h, ZSH);
    for (i = [0:3]) t([ln_poles[i], yl], i < 2 ? "L" : "N", 1.9, h, ZSH);
    for (i = [0:2]) t([ow_poles[i], yl], ["0V", "DQ", "3V3"][i], 1.2, h, ZSH);
    t([(knx_box[0] + knx_box[2]) / 2, yl], "KNX", 1.9, h, ZSH);
}
module schrift_blende(unten, h) {
    yb = YO + KT + KL + 1.6; yt = H - YO - KT - KL - 1.6;
    if (unten) {
        for (i = [0:3]) t([ux_poles[i], yb], i < 2 ? "Nx" : "Ux", 1.6, h, KZ);
        for (i = [0:3]) t([ln_poles[i], yb], i < 2 ? "L" : "N", 1.9, h, KZ);
        for (i = [0:2]) t([ow_poles[i], yb], ["0V", "DQ", "3V3"][i], 1.2, h, KZ);
        t([(knx_box[0] + knx_box[2]) / 2, yb], "KNX", 1.9, h, KZ);
    } else {
        for (k = [0:23]) t([top_poles[k], yt], k % 2 == 0 ? "A" : "N", 1.4, h, KZ);
    }
}
module schrift_kappe(h) {
    T = 3.0; Z = ZFR + T;
    for (i = [0:11]) t([leds[i][0], leds[i][1] + 3.4], str(i + 1), 2.6, h, Z);
    t([led_netz[0], led_netz[1] + 3.0], "NETZ", 1.6, h, Z);
    t([btn_hand[0], btn_hand[1] - 4.3], "HAND", 1.6, h, Z);
    t([progled[0], progled[1] + 3.0], "PROG", 1.6, h, Z);
    t([boot[0], boot[1] + 2.3], "BOOT", 1.2, h, Z);
    t([rst[0], rst[1] + 2.3], "RST", 1.2, h, Z);
    t([17.5, HY1 - 5.2], "OpenKNX", 3.0, h, Z, "left");
    t([90.5, HY1 - 5.2], "HZA-12  HEIZUNGSAKTOR 12-FACH", 1.9, h, Z, "right");
    t([55, HY0 + 4.6], "Stellantriebe 24 - 230 V", 1.5, h, Z);
}
module kappe() {
    T = 3.0;
    difference() {
        translate([0, HY0, ZFR]) cube([W, HY1 - HY0, T]);
        for (p = concat(btns, [btn_hand])) translate([p[0], p[1], ZFR - 1]) cylinder(d = KK, h = T + 2, $fn = 48);
        for (p = concat(leds, [led_netz, led_hand, progled])) translate([p[0], p[1], ZFR - 1]) cylinder(d = 3.0, h = T + 2);
        for (p = [prog, boot, rst]) translate([p[0], p[1], ZFR - 1]) cylinder(d = 2.5, h = T + 2);
        translate([usb[0], usb[1], ZFR - 1]) hull() for (s = [-1, 1]) translate([s * 3.6, 0, 0]) cylinder(d = 4.6, h = T + 2);
        for (m = mags) translate([m[0], m[1], ZFR - 0.01]) cylinder(d = 6.3, h = 2.2);
        schrift_kappe(2);
    }
}
module tasten_alle() for (p = concat(btns, [btn_hand])) translate([p[0], p[1], 0]) tastenkappe();
// --- nur Vorschau: Platinen, Klemmen, Stecker als Platzhalter ---
module d_pcb() { translate([XO, H - YO - 86, ZB]) cube([101, 86, 1.6]); translate([XO, H - FYO - 36, ZF]) cube([101, 36, 1.6]); }
module d_klemme() { for (x = top_poles) translate([x - 1.7, H - YO - 16.6, ZBT]) cube([3.4, 16.6, 14.0]);
                    for (x = bot_poles) translate([x - 1.7, YO, ZBT]) cube([3.4, 16.6, 14.0]); }
module d_hebel() { for (x = top_poles) translate([x - 1.2, H - YO - 14.5, ZBT + 14.0]) cube([2.4, 10, 2.35]);
                   for (x = bot_poles) translate([x - 1.2, YO + 4.5, ZBT + 14.0]) cube([2.4, 10, 2.35]); }
module d_knx_rot() translate([knx_box[0] + 0.5, knx_box[1] + 1, ZBT]) cube([(knx_box[2] - knx_box[0]) / 2 - 0.5, knx_box[3] - knx_box[1] - 2, 11]);
module d_knx_sw() translate([(knx_box[0] + knx_box[2]) / 2, knx_box[1] + 1, ZBT]) cube([(knx_box[2] - knx_box[0]) / 2 - 0.5, knx_box[3] - knx_box[1] - 2, 11]);
module d_taster() for (p = concat(btns, [btn_hand, prog])) translate([p[0] - 2.1, p[1] - 1.6, ZFT]) cube([4.2, 3.2, SWH]);
module dummies() {
    color([0.1, 0.45, 0.2]) d_pcb(); color([0.75, 0.75, 0.75]) d_klemme(); color([1, 0.55, 0]) d_hebel();
    color([0.8, 0.1, 0.1]) d_knx_rot(); color([0.15, 0.15, 0.15]) d_knx_sw(); color("silver") d_taster();
}
// 2D-Schnitt in der Ebene x = xc (Ansicht von der Seite), jedes Teil in eigener Farbe
module sl(xc) linear_extrude(0.2) projection(cut = true) rotate([0, 90, 0]) translate([-xc, 0, 0]) children();
module schnitt2d(xc) rotate([0, 0, -90]) mirror([1, 0, 0]) {
    color([0.12,0.12,0.12]) sl(xc) oberteil();
    color([0.2,0.2,0.2]) sl(xc) { blende(true); blende(false); }
    color([0.3,0.3,0.3]) sl(xc) unterteil();
    color([0.45,0.45,0.45]) sl(xc) kappe();
    color([0.6,0.6,0.65]) sl(xc) tasten_alle();
    translate([0, 0, 0.3]) { color([0.1,0.45,0.2]) sl(xc) d_pcb(); color([0.75,0.75,0.75]) sl(xc) d_klemme(); color([1,0.55,0]) sl(xc) d_hebel();
        color([0.8,0.1,0.1]) sl(xc) d_knx_rot(); color("silver") sl(xc) d_taster(); }
}
if (part == "oberteil") oberteil();
else if (part == "tasten") tasten_alle();
else if (part == "kappe_schrift") schrift_kappe(TD);
else if (part == "unterteil") unterteil();
else if (part == "kappe") kappe();
else if (part == "blende_unten") blende(true);
else if (part == "blende_oben") blende(false);
else if (part == "blende_schrift") { schrift_blende(true, TD); schrift_blende(false, TD); }
else if (part == "vorschau_offen") { color([0.08,0.08,0.08]) { oberteil(); unterteil(); } color([0.25,0.25,0.25]) tasten_alle(); dummies(); }
else if (part == "schnitt2d_klemme") schnitt2d(bot_poles[4]);
else if (part == "schnitt2d_taste") schnitt2d(btns[5][0]);
else if (part == "schnitt_klemme") intersection() { union() { color([0.08,0.08,0.08]) { oberteil(); unterteil(); kappe(); } color([0.25,0.25,0.25]) tasten_alle(); dummies(); } translate([0, -1, -5]) cube([bot_poles[4], H + 2, 80]); }
else if (part == "schnitt_taste") intersection() { union() { color([0.08,0.08,0.08]) { oberteil(); unterteil(); kappe(); } color([0.35,0.35,0.35]) tasten_alle(); dummies(); } translate([btns[5][0], -1, -5]) cube([W, H + 2, 80]); }
else if (part == "tastenkappe") color([0.25,0.25,0.25]) translate([0, 0, -ZFT]) tastenkappe();
else { color([0.08,0.08,0.08]) { oberteil(); unterteil(); kappe(); } color([0.14,0.14,0.14]) { blende(true); blende(false); } color("white") { schrift_kappe(TD); schrift_blende(true, TD); schrift_blende(false, TD); } color([0.25,0.25,0.25]) tasten_alle(); dummies(); }
''')
open(CASE / 'HZA12_Gehaeuse.scad', 'w').write('\n'.join(L))
print('ok')
