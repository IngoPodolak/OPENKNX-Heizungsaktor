#!/bin/bash
# Freerouting auf einer schon (fast) fertigen Platine fortsetzen: Bestand + fehlende Verbindungen
cd "$(dirname "$0")"
FR=${FREEROUTING:-./freerouting.jar}
P=$1; N=$(basename $P .kicad_pcb)
python3 - <<P1 2>/dev/null
import pcbnew
b = pcbnew.LoadBoard('$P')
for z in [b.GetArea(i) for i in range(b.GetAreaCount())]:
    if not z.GetIsRuleArea():
        b.Remove(z)
pcbnew.ExportSpecctraDSN(b, '/tmp/$N.c.dsn')
P1
timeout ${FRTIME:-1500} xvfb-run -a java -jar "$FR" -de /tmp/$N.c.dsn -do /tmp/$N.c.ses -mp ${PASSES:-30} -mt 1 > /tmp/$N.c.log 2>&1
python3 ses_import.py $P /tmp/$N.c.ses 2>&1 | grep -v leak
python3 finish.py $P | tail -1
for n in GND GNDK; do python3 stitch.py $P $n 2>/dev/null | tail -1; done
rm -f /tmp/$N.c.rpt; python3 drc.py $P /tmp/$N.c.rpt 2>&1 | grep -v leak
