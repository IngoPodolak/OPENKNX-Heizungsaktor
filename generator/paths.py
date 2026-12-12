"""Zentrale Pfade – alles relativ zum Repository."""
from pathlib import Path
GEN = Path(__file__).resolve().parent
ROOT = GEN.parent
KICAD = ROOT / 'hardware' / 'kicad'
LIBDIR = KICAD / 'lib' / 'HZA.pretty'
FAB = ROOT / 'hardware' / 'fertigung'
CASE = ROOT / 'gehaeuse'
def pcb_path(name):
    return str(KICAD / name / f'{name}.kicad_pcb')
