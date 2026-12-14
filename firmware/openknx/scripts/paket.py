#!/usr/bin/env python3
"""Baut das Release-Paket im OpenKNX-Format: ETS-Beschreibung erzeugen, Firmware bauen, alles zusammenpacken.

Aufruf im Ordner firmware/openknx:  python3 scripts/paket.py [Pfad zu OpenKNXproducer]
Voraussetzungen: Bibliotheken unter lib/ (scripts/abhaengigkeiten.sh), PlatformIO, OpenKNXproducer.
Die knxprod selbst entsteht erst auf einem Windows-Rechner mit ETS (ETS-Applikation/Build-knxprod.ps1 im Paket).
"""
import os
import re
import shutil
import subprocess
import sys
import zipfile

NAME = 'Heizungsaktor'          # Name der XML-Datei in src/
PRODUKT = 'HZA-12'
UMGEBUNG = 'release_HZA12'
FIRMWARE = f'firmware-{PRODUKT}.uf2'


def lauf(*cmd, **kw):
    print('>', ' '.join(cmd))
    subprocess.run(cmd, check=True, **kw)


def main():
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    producer = sys.argv[1] if len(sys.argv) > 1 else shutil.which('OpenKNXproducer') or '/usr/local/bin/OpenKNXproducer'
    env = dict(os.environ, DOTNET_SYSTEM_GLOBALIZATION_INVARIANT='1')
    shutil.rmtree('release', ignore_errors=True)
    os.makedirs('release/data')

    # 1. ETS-Beschreibung und knxprod.h (ohne ETS entsteht hier keine knxprod, das ist in Ordnung)
    lauf(producer, 'create', '--Debug', '--NoXsd', f'--Output=release/{NAME}.knxprod',
         '--HeaderFileName=include/knxprod.h', f'src/{NAME}.xml', env=env)
    if not os.path.exists(f'src/{NAME}.debug.xml'):
        sys.exit('OpenKNXproducer hat keine debug.xml erzeugt')
    shutil.copy(f'src/{NAME}.debug.xml', f'release/data/{NAME}.xml')
    if os.path.isdir(f'src/{NAME}.baggages'):
        shutil.copytree(f'src/{NAME}.baggages', f'release/data/{NAME}.baggages')
    if os.path.exists(f'release/{NAME}.knxprod'):
        os.remove(f'release/{NAME}.knxprod')

    # 2. Firmware
    lauf('pio', 'run', '-e', UMGEBUNG)
    ziel = f'release/Firmware/{PRODUKT}'
    os.makedirs(ziel)
    shutil.copy(f'.pio/build/{UMGEBUNG}/firmware.uf2', f'{ziel}/{FIRMWARE}')

    # 3. Skripte und Inhaltsverzeichnis wie bei OpenKNX-Releases
    wieder = 'lib/OGM-Common/scripts/setup/reusable'
    shutil.copy(f'{wieder}/data/Upload-Firmware-Generic-RP2040.ps1', 'release/data/')
    with open(f'{ziel}/USB-Upload-Firmware.ps1', 'w') as f:
        f.write(f'../../data/Upload-Firmware-Generic-RP2040.ps1 {FIRMWARE}\n')
    os.makedirs('release/ETS-Applikation')
    shutil.copy(f'{wieder}/Build-knxprod.ps1', 'release/ETS-Applikation/')
    shutil.copy('scripts/Liesmich-Release.txt', 'release/Liesmich.txt')
    with open('release/data/content.xml', 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<Content>\n'
                f'    <ETSapp Name="{NAME}" XmlFile="{NAME}.xml" />\n    <Products>\n'
                f'         <Product Name="{PRODUKT}" Firmware="../Firmware/{PRODUKT}/{FIRMWARE}" Processor="RP2040" />\n'
                '    </Products>\n</Content>\n')
    shutil.copy('dependencies.txt', 'release/data/')

    # 4. Versionsnummer wie OpenKNX: Applikationsversion (hoch.niedrig) und Firmware-Revision
    kopf = open('include/knxprod.h', encoding='utf-8').read()
    v = int(re.search(r'#define MAIN_ApplicationVersion (\d+)', kopf).group(1))
    rev = int(re.search(r'const uint8_t firmwareRevision = (\d+)', open('src/main.cpp').read()).group(1))
    version = f'{v // 16}.{v % 16}.{rev}'
    zipname = f'release/{PRODUKT}-Heizungsaktor-{version}.zip'
    with zipfile.ZipFile(zipname, 'w', zipfile.ZIP_DEFLATED) as z:
        for wurzel, _, dateien in os.walk('release'):
            for d in sorted(dateien):
                p = os.path.join(wurzel, d)
                if p != zipname:
                    z.write(p, os.path.relpath(p, 'release'))
    # 5. Ablage im Repository wie bei allen Geräten der Familie: firmware/release/<KÜRZEL>-<Gerät>-<Version>.zip und .uf2
    os.makedirs('../release', exist_ok=True)
    shutil.copy(zipname, '../release/')
    shutil.copy(f'{ziel}/{FIRMWARE}', f'../release/{PRODUKT}-Heizungsaktor-{version}.uf2')
    print('fertig:', zipname, '-> ../release/')


if __name__ == '__main__':
    main()
