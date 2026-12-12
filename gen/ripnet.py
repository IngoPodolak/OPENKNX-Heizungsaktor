"""Alle nicht gesperrten Bahnen/Vias der genannten Netze entfernen: ripnet.py <pcb> NETZ [NETZ ...]"""
import sys, pcbnew
p = sys.argv[1]; nets = set(sys.argv[2:])
b = pcbnew.LoadBoard(p)
tr = [t for t in b.GetTracks() if t.GetNetname() in nets and not t.IsLocked()]
for t in tr:
    b.Remove(t)
b.Save(p); print('entfernt', len(tr))
