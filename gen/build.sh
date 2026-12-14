#!/bin/bash
# Erzeugungskette HZA-12 (v2.0). Aufruf: ./build.sh [alles|platinen|routen|rest]
# Voraussetzungen: KiCad 7/8 (pcbnew-Python, kicad-cli), Python 3 (numpy, pillow, shapely),
# gcc, Java 17+ mit freerouting.jar (FREEROUTING=/pfad/freerouting.jar), xvfb-run, OpenSCAD, rsvg-convert.
set -e
cd "$(dirname "$0")"
STEP=${1:-alles}

libs() {
  [ -f librouter.so ] || gcc -O3 -shared -fPIC -o librouter.so router.c
  [ -f libpf.so ] || gcc -O3 -shared -fPIC -o libpf.so pf.c
}
platinen() {
  python3 fplib.py
  python3 design.py
  python3 pcb.py base       # ACHTUNG: überschreibt die Grundplatine; "front" bzw. "beide" auch die Frontplatine
}
routen() {
  libs
  ./route_base.sh           # Freerouting + Restverbindungen + Zonen + DRC (Bericht /tmp/base.drc.rpt)
  ./route_front.sh          # dito Front (Bericht /tmp/front.drc.rpt)
  # Nacharbeit einzelner Verbindungen auf einer fast fertigen Platine:
  #   ./fr_continue.sh ../leistung/HZA12_Base.kicad_pcb
}
rest() {
  python3 sch.py --link
  kicad-cli sch export pdf ../leistung/HZA12_Base.kicad_sch -o "../leistung/Schaltplan Grundplatine.pdf"
  kicad-cli sch export pdf ../front/HZA12_Front.kicad_sch -o "../front/Schaltplan Frontplatine.pdf"
  for P in ../leistung/HZA12_Base.kicad_pcb ../front/HZA12_Front.kicad_pcb; do
    B=$(basename $P .kicad_pcb)
    ./render.sh $P F.Cu,B.Cu,Edge.Cuts,F.SilkS ../docs/bilder/${B}_Layout.png 2400
    ./render.sh $P F.SilkS,F.Fab,Edge.Cuts,F.Paste ../docs/bilder/${B}_Bestueckung.png 2400
  done
  python3 fab.py
  # Gehäuse: gemeinsamer Generator der Gerätefamilie (liest die Platinen)
  python3 ../common/werkzeuge/gehaeuse.py ../gehaeuse/gehaeuse.json --rot --bilder
  for p in unterteil riegel kappe kappe_weiss kappe_rot blende_oben blende_oben_weiss blende_unten blende_unten_weiss blende_unten_rot tasten taste_prog_rot; do
    openscad -o ../gehaeuse/stl/HZA-12_$p.stl -D "teil=\"$p\"" ../gehaeuse/HZA-12_Gehaeuse_Druck.scad
  done
}
case $STEP in
  platinen) platinen ;;
  routen) routen ;;
  rest) rest ;;
  alles) platinen; routen; rest ;;
esac
