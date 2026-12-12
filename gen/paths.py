"""Zentrale Pfade – alles relativ zum Repository (Aufbau wie OPENKNX-Schaltaktor)."""
from pathlib import Path
GEN = Path(__file__).resolve().parent
ROOT = GEN.parent
LIBDIR = ROOT / 'lib' / 'HZA.pretty'
FAB = ROOT / 'fertigung'
CASE = ROOT / 'gehaeuse'
BOARD_DIR = {'HZA12_Base': ROOT / 'leistung', 'HZA12_Front': ROOT / 'front'}
KICAD = ROOT          # Kompatibilität
def board_dir(name):
    return BOARD_DIR[name]
def pcb_path(name):
    return str(BOARD_DIR[name] / f'{name}.kicad_pcb')
