#!/bin/bash
# Grundplatine v4.0 routen. Die Netzleitungen legt pcb.py fest (gesperrt); hier wird nur die Schutzkleinspannung verlegt.
# Ablauf: Routing-Sperren um das Netz (+6,4 mm) -> Freerouting -> fehlende Verbindungen -> Sperren entfernen
#         -> Masseflächen -> Vernähung -> DRC
cd "$(dirname "$0")"
FR=${FREEROUTING:-./freerouting.jar}
P=../leistung/HZA12_Base.kicad_pcb
python3 - <<P1 2>/dev/null
import pcbnew, pcb
b = pcbnew.LoadBoard('$P')
pcb.add_route_keepouts(b)            # nur während des Routens: Schutzkleinspannung bleibt 6,4 mm vom Netz weg
b.Save('$P')
for z in [b.GetArea(i) for i in range(b.GetAreaCount())]:
    if not z.GetIsRuleArea():
        b.Remove(z)                  # GND ohne Flächen exportieren -> Freerouting verlegt GND als Leiterbahnen
pcbnew.ExportSpecctraDSN(b, '${TMPDIR:-/tmp}/HZA12_Base.dsn')
P1
[ -n "$NOFR" ] || timeout ${FRTIME:-2400} xvfb-run -a java -jar "$FR" -de ${TMPDIR:-/tmp}/HZA12_Base.dsn -do ${TMPDIR:-/tmp}/HZA12_Base.ses -mp ${PASSES:-150} -mt 1 > ${TMPDIR:-/tmp}/fr_base.log 2>&1
python3 ses_import.py $P ${TMPDIR:-/tmp}/HZA12_Base.ses 2>&1 | grep -v leak
python3 fixup.py $P base route '[]' 2>/dev/null | grep "^\[" | python3 -c "import json,sys; f=json.load(sys.stdin); print('Signal fehlend', len(f), [c[0] for c in f])"
for i in 1 2 3; do python3 dangling.py $P 2>/dev/null | tail -1; done
python3 - <<P2 2>/dev/null
import pcbnew
b = pcbnew.LoadBoard('$P')
for z in [b.GetArea(i) for i in range(b.GetAreaCount())]:
    if z.GetIsRuleArea() and z.GetZoneName() == 'Routing-Sperre':
        b.Remove(z)
b.Save('$P')
print('Routing-Sperren entfernt')
P2
python3 finish.py $P | tail -1
python3 stitch.py $P GND 2>&1 | grep -v "leak\|keine" | tail -1
rm -f ${TMPDIR:-/tmp}/base.drc.rpt; python3 drc.py $P ${TMPDIR:-/tmp}/base.drc.rpt 2>&1 | grep -v leak
