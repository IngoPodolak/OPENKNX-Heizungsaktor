#!/bin/bash
# Frontplatine routen: Freerouting -> fehlende Verbindungen -> Zonen -> Vernähung -> DRC
cd "$(dirname "$0")"
FR=${FREEROUTING:-./freerouting.jar}
P=../front/HZA12_Front.kicad_pcb
python3 - <<P1 2>/dev/null
import pcbnew
b = pcbnew.LoadBoard('$P')
for z in [b.GetArea(i) for i in range(b.GetAreaCount())]:
    if not z.GetIsRuleArea():
        b.Remove(z)
pcbnew.ExportSpecctraDSN(b, '/tmp/HZA12_Front.dsn')
P1
timeout ${FRTIME:-2400} xvfb-run -a java -jar "$FR" -de /tmp/HZA12_Front.dsn -do /tmp/HZA12_Front.ses -mp ${PASSES:-100} -mt 1 > /tmp/fr_front.log 2>&1
python3 ses_import.py $P /tmp/HZA12_Front.ses 2>&1 | grep -v leak
python3 fixup.py $P front route '[]' 2>/dev/null | grep "^\[" | python3 -c "import json,sys; f=json.load(sys.stdin); print('Signal fehlend', len(f), [c[0] for c in f])"
python3 finish.py $P | tail -1
python3 stitch.py $P GND 2>&1 | grep -v "leak\|keine" | tail -1
rm -f /tmp/front.drc.rpt; python3 drc.py $P /tmp/front.drc.rpt 2>&1 | grep -v leak
