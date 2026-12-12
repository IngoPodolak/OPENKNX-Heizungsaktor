#!/bin/bash
# Erzeugungskette HZA-12. Aufruf: ./build.sh [alles|platinen|routen|rest]
# Voraussetzungen: KiCad 7/8 (pcbnew-Python, kicad-cli), Python 3 (numpy, pillow, shapely),
# gcc, Java 17+ mit freerouting.jar (FREEROUTING=/pfad/freerouting.jar), OpenSCAD, rsvg-convert.
set -e
cd "$(dirname "$0")"
STEP=${1:-alles}
FR=${FREEROUTING:-./freerouting.jar}
K=../hardware/kicad

libs() {
  [ -f librouter.so ] || gcc -O3 -shared -fPIC -o librouter.so router.c
  [ -f libpf.so ] || gcc -O3 -shared -fPIC -o libpf.so pf.c
}
platinen() {
  python3 fplib.py
  python3 design.py
  python3 pcb.py            # ACHTUNG: überschreibt beide .kicad_pcb (nur feste Vorverlegungen bleiben)
}
routen() {
  libs
  for B in HZA12_Base HZA12_Front; do
    P=$K/$B/$B.kicad_pcb
    python3 -c "import pcbnew; b=pcbnew.LoadBoard('$P'); pcbnew.ExportSpecctraDSN(b, '/tmp/$B.dsn')"
    xvfb-run -a java -jar "$FR" -de /tmp/$B.dsn -do /tmp/$B.ses -mp 40 -mt 1
    python3 ses_import.py $P /tmp/$B.ses
    which=$([ $B = HZA12_Base ] && echo base || echo front)
    python3 fixup.py $P $which        # Restverbindungen mit eigenem Router
    python3 finish.py $P              # Zonen füllen
    python3 stitch.py $P              # GND-Inseln vernähen
    python3 drc.py $P /tmp/$B.drc.rpt
  done
}
rest() {
  python3 sch.py --link
  for B in HZA12_Base HZA12_Front; do
    kicad-cli sch export pdf $K/$B/$B.kicad_sch -o ../hardware/schaltplan/${B}_Schaltplan.pdf
    ./render.sh $K/$B/$B.kicad_pcb F.Cu,B.Cu,Edge.Cuts,F.SilkS ../hardware/bilder/${B}_Layout.png 2400
    ./render.sh $K/$B/$B.kicad_pcb F.SilkS,F.Fab,Edge.Cuts,F.Paste ../hardware/bilder/${B}_Bestueckung.png 2400
  done
  python3 fab.py
  python3 housing.py
  for p in oberteil oberteil_schrift unterteil kappe kappe_schrift; do
    openscad -o ../gehaeuse/stl/HZA12_$p.stl -D "part=\"$p\"" ../gehaeuse/HZA12_Gehaeuse.scad
  done
}
case $STEP in
  platinen) platinen ;;
  routen) routen ;;
  rest) rest ;;
  alles) platinen; routen; rest ;;
esac
