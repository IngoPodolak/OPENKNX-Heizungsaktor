// HZA-12 Heizungsaktor – Gehäuse 6 TE (DIN 43880), automatisch erzeugt
// Teile: part = "oberteil" | "unterteil" | "kappe" | "alle"
part = "alle";
$fn = 28;
W = 106.0; H = 90.0;
ZSH = 45; ZFR = 57.5; WALL = 2; WY = 1.8;
HY0 = 22.5; HY1 = 67.5;
ZB = 24.0; ZBT = ZB + 1.6; ZF = 50.0; ZFT = ZF + 1.6;

top_poles = [7.75, 11.25, 16.25, 19.75, 23.25, 26.75, 30.25, 33.75, 37.25, 40.75, 44.25, 47.75, 51.25, 54.75, 59.75, 63.25, 66.75, 70.25, 73.75, 77.25, 80.75, 84.25, 87.75, 91.25, 94.75, 98.25];
bot_poles = [7.75, 11.25, 14.75, 18.25, 93.50, 97.00, 100.50];
leds = [[16.50, 43.90], [19.50, 43.90], [23.50, 43.90], [26.50, 43.90], [30.50, 43.90], [33.50, 43.90], [37.50, 43.90], [40.50, 43.90], [44.50, 43.90], [47.50, 43.90], [51.50, 43.90], [54.50, 43.90], [60.00, 43.90], [63.00, 43.90], [67.00, 43.90], [70.00, 43.90], [74.00, 43.90], [77.00, 43.90], [81.00, 43.90], [84.00, 43.90], [88.00, 43.90], [91.00, 43.90], [95.00, 43.90], [98.00, 43.90]];
btns = [[18.00, 38.00], [25.00, 38.00], [32.00, 38.00], [39.00, 38.00], [46.00, 38.00], [53.00, 38.00], [61.50, 38.00], [68.50, 38.00], [75.50, 38.00], [82.50, 38.00], [89.50, 38.00], [96.50, 38.00]];
prog = [59.50, 29.00];
progled = [63.90, 29.00];
usb_x = 13.39;
knx_x = 9.00;
base_holes = [[102.10, 68.00], [101.70, 24.00], [101.70, 33.40]];
base_rest = [[4.00, 48.00], [4.00, 28.00], [52.50, 40.00]];
front_holes = [[100.00, 28.50], [82.50, 28.50]];
mags = [[6, 27], [W-6, 27], [6, 63], [W-6, 63]];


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
