#!/bin/bash
# Routing einer Platine: Freerouting + Nachbesserung + Zonen + Vernähung + DRC
# Aufruf: ./route.sh base|front   (FREEROUTING=/pfad/freerouting.jar)
set -e
cd "$(dirname "$0")"
FR=${FREEROUTING:-./freerouting.jar}
case $1 in base) B=HZA12_Base; D=../leistung;; front) B=HZA12_Front; D=../front;; esac
P=$D/$B.kicad_pcb
python3 -c "import pcbnew; b=pcbnew.LoadBoard('$P'); print(pcbnew.ExportSpecctraDSN(b, '/tmp/$B.dsn'))" 2>&1 | grep -v leak
timeout ${FRTIME:-1500} xvfb-run -a java -jar "$FR" -de /tmp/$B.dsn -do /tmp/$B.ses -mp ${PASSES:-40} -mt 1 > /tmp/$B.fr.log 2>&1 || true
python3 ses_import.py $P /tmp/$B.ses 2>&1 | grep -v leak
timeout 1100 python3 fixup.py $P $1 2>&1 | grep -v "leak\|^FAIL" | tail -2
python3 finish.py $P 2>&1 | tail -1
for n in GND GNDK; do python3 stitch.py $P $n 2>&1 | grep -v "leak\|keine" | tail -1; done
rm -f /tmp/$B.drc.rpt; python3 drc.py $P /tmp/$B.drc.rpt 2>&1 | grep -v leak
