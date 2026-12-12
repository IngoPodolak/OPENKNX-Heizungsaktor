"""Erzeugt das OpenSCAD-Gehäuse (6 TE, DIN 43880) für HZA-12 aus den Platinendaten."""
from paths import GEN, ROOT, KICAD, LIBDIR, FAB, CASE, pcb_path, board_dir
import json
import design

w = json.load(open(CASE / 'klemmen.json'))
LED_X = design.LED_X
F = design.front_board()
fp = {c.ref: c.pos for c in F.comps}

W, H = 106.0, 90.0
XO, YO = 2.5, 2.0          # Basisplatine im Gehäuse
FYO = 23.5                 # Frontplatine (y nach unten) im Gehäuse
ZB = 24.0                  # Unterkante Basisplatine
ZF = 50.0                  # Unterkante Frontplatine


def bx(px):
    return XO + px


def by(py):
    return H - (YO + py)


def fy(py):
    return H - (FYO + py)


L = []
L.append(f'''// HZA-12 Heizungsaktor – Gehäuse 6 TE (DIN 43880), automatisch erzeugt
// Teile: part = "oberteil" | "unterteil" | "kappe" | "alle"
part = "alle";
$fn = 28;
W = {W}; H = {H};
ZSH = 45; ZFR = 57.5; WALL = 2; WY = 1.8;
HY0 = 22.5; HY1 = 67.5;
ZB = {ZB}; ZBT = ZB + 1.6; ZF = {ZF}; ZFT = ZF + 1.6;
''')

# --- Klemmen
top_poles = [x for r in ('J1', 'J2', 'J3') for x in w[r]['xs']]
bot_poles = [x for r in ('J4', 'J6') for x in w[r]['xs']]
L.append('top_poles = [' + ', '.join(f'{bx(x):.2f}' for x in top_poles) + '];')
L.append('bot_poles = [' + ', '.join(f'{bx(x):.2f}' for x in bot_poles) + '];')
L.append('leds = [' + ', '.join(f'[{bx(x + d):.2f}, {fy(22.6):.2f}]' for x in LED_X for d in (-1.5, 1.5)) + '];')
L.append('btns = [' + ', '.join(f'[{bx(x):.2f}, {fy(28.5):.2f}]' for x in LED_X) + '];')
sw14, d4 = fp['SW14'], fp['D4']
usb_x = bx(1.8 + 9.09)
L.append(f'''prog = [{bx(sw14[0]):.2f}, {fy(sw14[1]):.2f}];
progled = [{bx(d4[0]):.2f}, {fy(d4[1]):.2f}];
usb_x = {usb_x:.2f};
knx_x = {bx(6.5):.2f};
base_holes = [{', '.join(f'[{bx(x):.2f}, {by(y):.2f}]' for x, y in ((99.6, 20), (99.2, 64), (99.2, 54.6)))}];
base_rest = [[{bx(1.5):.2f}, {by(40):.2f}], [{bx(1.5):.2f}, {by(60):.2f}], [{bx(50):.2f}, {by(48):.2f}]];
front_holes = [{', '.join(f'[{bx(x):.2f}, {fy(y):.2f}]' for x, y in ((97.5, 38.0), (80.0, 38.0)))}];
mags = [[6, 27], [W-6, 27], [6, 63], [W-6, 63]];
''')

L.append(r'''
module shell_outer() {
    cube([W, H, ZSH]);
    translate([0, HY0, 0]) cube([W, HY1 - HY0, ZFR]);
}
module shell_inner() {
    translate([WALL, WY, -1]) cube([W - 2*WALL, H - 2*WY, ZSH - WALL + 1]);
    translate([WALL, HY0 + WALL, -1]) cube([W - 2*WALL, HY1 - HY0 - 2*WALL, ZFR - WALL + 1]);
    // Aufnahme Frontplatine (Kanten liegen an Stufen an)
    translate([WALL, HY0 + 0.8, ZSH]) cube([W - 2*WALL, HY1 - HY0 - 1.6, ZFT + 0.3 - ZSH]);
}
module oberteil() {
    difference() {
        union() {
            difference() { shell_outer(); shell_inner(); }
            // Schraubdome Frontplatine
            for (p = front_holes) translate([p[0], p[1], ZFT]) cylinder(d = 5.5, h = ZFR - WALL - ZFT + 0.01);
            // Seitliche Schraubleisten-Gegenstücke sind im Unterteil
        }
        for (p = front_holes) translate([p[0], p[1], ZFT - 1]) cylinder(d = 2.2, h = 5);
        // Drahteinführungen oben/unten
        for (x = top_poles) translate([x - 1.7, H - WY - 1, ZBT + 1.0]) cube([3.4, WY + 2, 5.0]);
        for (x = bot_poles) translate([x - 1.7, -1, ZBT + 1.0]) cube([3.4, WY + 2, 5.0]);
        // Betätigungsschlitze für die Hebel (Schulterfläche)
        for (x = top_poles) translate([x - 1.4, H - WY - 12.5 + 0.5, ZSH - WALL - 1]) cube([2.8, 12.0, WALL + 2]);
        for (x = bot_poles) translate([x - 1.4, WY + 0.5, ZSH - WALL - 1]) cube([2.8, 12.0, WALL + 2]);
        // LED-Fenster
        for (p = leds) translate([p[0], p[1], ZFR - WALL - 1]) cylinder(d = 2.2, h = WALL + 2);
        // Tasten: federnde Zungen (U-Schlitz)
        for (p = btns) translate([p[0], p[1], ZFR - WALL - 1]) difference() {
            translate([-3.3, -3.0, 0]) cube([6.6, 5.6, WALL + 2]);
            translate([-2.7, -3.1, -1]) cube([5.4, 5.1, WALL + 4]);
        }
        // PROG-Taster (Stift) und PROG-LED
        translate([prog[0], prog[1], ZFR - WALL - 1]) cylinder(d = 1.8, h = WALL + 2);
        translate([progled[0], progled[1], ZFR - WALL - 1]) cylinder(d = 2.2, h = WALL + 2);
        // USB-C (Oberseite Buckel)
        translate([usb_x - 4.9, HY1 - WALL - 1, ZFT + 0.6]) cube([9.8, WALL + 2, 4.2]);
        // KNX-Busklemme (Unterseite Buckel)
        translate([knx_x - 6.0, HY0 - 1, ZSH - 0.01]) cube([12.0, WALL + 2, ZFR - WALL - ZSH + 0.2]);
        // Freistellung Stufe für XIAO-Modul und KNX-Klemme
        translate([WALL, HY1 - WALL - 0.01, ZF - 1]) cube([usb_x + 8 - WALL, 1.2, ZFR - WALL - ZF + 1]);
        // Stahlscheiben (Ø8×1) für die Magnetkappe
        for (m = mags) translate([m[0], m[1], ZFR - 1.0]) cylinder(d = 8.3, h = 2);
        // Schraublöcher seitlich (in Leisten des Unterteils)
        for (x = [-1, W - WALL - 1]) for (y = [35, 55]) translate([x, y, 5.5]) rotate([0, 90, 0]) cylinder(d = 2.8, h = WALL + 2);
        // Lüftungsschlitze Schulter (unten, Netzteilbereich)
        for (i = [0:5]) translate([30 + i * 5, WY + 14, ZSH - WALL - 1]) cube([2, 5, WALL + 2]);
        schrift_oberteil(2);
    }
    // Druckstößel unter den Tastenzungen
    for (p = btns) translate([p[0], p[1] + 0.3, ZFT + 2.7]) cylinder(d = 2.6, h = ZFR - WALL - ZFT - 2.7 + 0.01);
}
module unterteil() {
    difference() {
        union() {
            translate([WALL + 0.15, WY + 0.15, 0]) cube([W - 2*WALL - 0.3, H - 2*WY - 0.3, 2.5]);
            // Schraubleisten links/rechts
            for (x = [WALL + 0.15, W - WALL - 0.15 - 4]) translate([x, 30, 0]) cube([4, 30, 8.5]);
            // Platinenauflagen
            for (p = base_holes) translate([p[0], p[1], 0]) cylinder(d = 5, h = ZB);
            for (p = base_rest) translate([p[0], p[1], 0]) cylinder(d = 3, h = ZB);
            // DIN-Hutschiene: fester Haken oben
            translate([10, H/2 + 17.5, -2.6]) cube([W - 20, 3, 2.61]);
            translate([10, H/2 + 17.5 - 1.6, -2.6]) cube([W - 20, 1.7, 1.0]);
        }
        for (p = base_holes) translate([p[0], p[1], ZB - 8]) cylinder(d = 2.2, h = 9);
        for (x = [-1, W - 2]) for (y = [35, 55]) translate([x, y, 5.5]) rotate([0, 90, 0]) cylinder(d = 2.2, h = 8);
        // Aufputz-Befestigung (Senkkopf 3,5 mm)
        for (x = [14, W - 14]) translate([x, H/2, -0.01]) { cylinder(d = 3.8, h = 3); translate([0, 0, 1.0]) cylinder(d1 = 3.8, d2 = 7.5, h = 1.52); }
        // Federzunge unten: Freischnitt
        translate([W/2 - 9, WY + 6, -1]) difference() {
            cube([18, H/2 - 17.5 - WY - 6 + 3, 5]);
            translate([0.8, -1, -1]) cube([16.4, H/2 - 17.5 - WY - 6 + 3 - 0.8 + 1, 7]);
        }
    }
    // Rasthaken an der Federzunge
    translate([W/2 - 8.2, H/2 - 17.5 - 3, -2.6]) cube([16.4, 3, 2.61]);
    translate([W/2 - 8.2, H/2 - 17.5 - 0.1, -2.6]) cube([16.4, 1.7, 1.0]);
}
// Beschriftung: wird ausgespart und als eigener Körper (weiß) exportiert -> Zweifarbdruck schwarz/weiß
TD = 0.6;   // Schrifttiefe
FONT = "Liberation Sans:style=Bold";
module schrift_oberteil(h) {
    // Kanalnummern über den Hebeln (oben) und Anschlussbezeichnungen
    for (k = [0:11]) let(x = (top_poles[2 + 2*k] + top_poles[3 + 2*k]) / 2)
        translate([x, HY1 + 3.2, ZSH - TD]) linear_extrude(h) text(str(k + 1), size = 2.6, halign = "center", font = FONT);
    translate([(top_poles[0] + top_poles[1]) / 2, HY1 + 3.2, ZSH - TD]) linear_extrude(h) text("Ux", size = 2.2, halign = "center", font = FONT);
    for (i = [0:3]) translate([bot_poles[i], WY + 13.2, ZSH - TD]) linear_extrude(h) text(i < 2 ? "L" : "N", size = 2.4, halign = "center", font = FONT);
    translate([(bot_poles[4] + bot_poles[6]) / 2, WY + 13.2, ZSH - TD]) linear_extrude(h) text("1-Wire", size = 2.2, halign = "center", font = FONT);
    translate([knx_x, HY0 - 3.3, ZSH - TD]) linear_extrude(h) text("KNX", size = 2.4, halign = "center", font = FONT);
}
module schrift_kappe(h) {
    T = 3.0;
    for (i = [0:11]) translate([btns[i][0], leds[2*i][1] + 3.6, ZFR + T - TD]) linear_extrude(h) text(str(i + 1), size = 3, halign = "center", valign = "center", font = FONT);
    translate([6, HY1 - 8, ZFR + T - TD]) linear_extrude(h) text("OpenKNX", size = 3.2, font = FONT);
    translate([W - 6, HY1 - 8, ZFR + T - TD]) linear_extrude(h) text("HZA-12  HEIZUNGSAKTOR 12-FACH", size = 2.6, halign = "right", font = FONT);
    translate([W - 6, HY0 + 2.5, ZFR + T - TD]) linear_extrude(h) text("KNX  24-230 V AC/DC", size = 2.2, halign = "right", font = "Liberation Sans");
    translate([prog[0] - 3.5, prog[1], ZFR + T - TD]) linear_extrude(h) text("PROG", size = 1.8, halign = "right", valign = "center", font = FONT);
}
module kappe() {
    T = 3.0;
    difference() {
        union() {
            translate([0, HY0, ZFR]) cube([W, HY1 - HY0, T]);
            translate([0, HY1, ZF]) cube([usb_x + 9, 1.8, ZFR - ZF + T]);   // Lasche über USB-C
        }
        for (i = [0:11]) let(p = btns[i]) {
            translate([p[0] - 3.4, p[1] - 3.1, ZFR - 1]) cube([6.8, 5.8, T + 2]);
            translate([leds[2*i][0] - 1.5, leds[2*i][1] - 1.4, ZFR - 1]) cube([leds[2*i+1][0] - leds[2*i][0] + 3.0, 2.8, T + 2]);
        }
        translate([prog[0], prog[1], ZFR - 1]) cylinder(d = 2.5, h = T + 2);
        translate([progled[0], progled[1], ZFR - 1]) cylinder(d = 3.0, h = T + 2);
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
