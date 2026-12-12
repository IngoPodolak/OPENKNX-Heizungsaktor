"""Entfernt lose Leiterbahnenden (ein Durchgang je Aufruf, pcbnew verträgt kein wiederholtes Entfernen)."""
import sys
import pcbnew
p = sys.argv[1]
b = pcbnew.LoadBoard(p)
b.BuildConnectivity()
c = b.GetConnectivity()
tr = list(b.GetTracks())
dang = [t for t in tr if t.GetClass() == 'PCB_TRACK' and not t.IsLocked() and c.TestTrackEndpointDangling(t, False)]
for t in dang:
    b.Remove(t)
b.Save(p)
print(len(dang))
