#!/bin/bash
# Grundplatine routen: Freerouting -> fehlende Verbindungen -> GND/GNDK -> Zonen -> Vernähung -> DRC
cd "$(dirname "$0")"
FR=${FREEROUTING:-./freerouting.jar}
P=../leistung/HZA12_Base.kicad_pcb
python3 - <<P1 2>/dev/null
import pcbnew
b = pcbnew.LoadBoard('$P')
for z in [b.GetArea(i) for i in range(b.GetAreaCount())]:
    if not z.GetIsRuleArea():
        b.Remove(z)          # GND/GNDK ohne Flächen exportieren -> Freerouting verlegt sie als Leiterbahnen
pcbnew.ExportSpecctraDSN(b, '/tmp/HZA12_Base.dsn')
P1
[ -n "$NOFR" ] || timeout ${FRTIME:-2400} xvfb-run -a java -jar "$FR" -de /tmp/HZA12_Base.dsn -do /tmp/HZA12_Base.ses -mp ${PASSES:-150} -mt 1 > /tmp/fr_base.log 2>&1
python3 ses_import.py $P /tmp/HZA12_Base.ses 2>&1 | grep -v leak
python3 fixup.py $P base route '[]' 2>/dev/null | grep "^\[" | python3 -c "import json,sys; f=json.load(sys.stdin); print('Signal fehlend', len(f), [c[0] for c in f])"
python3 finish.py $P | tail -1
for n in GND GNDK; do python3 stitch.py $P $n 2>&1 | grep -v "leak\|keine" | tail -1; done
rm -f /tmp/base.drc.rpt; python3 drc.py $P /tmp/base.drc.rpt 2>&1 | grep -v leak
