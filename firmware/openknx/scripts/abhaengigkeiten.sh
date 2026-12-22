#!/bin/sh
# Holt die OpenKNX-Bibliotheken in den Ordner lib/ (Stand siehe dependencies.txt).
set -e
cd "$(dirname "$0")/../lib"
hole() { # Name, Adresse, Stand
    if [ ! -d "$1" ]; then git clone -q "$2" "$1"; fi
    git -C "$1" fetch -q --tags
    git -C "$1" checkout -q "$3"
    echo "$1: $3"
}
hole OGM-Common https://github.com/OpenKNX/OGM-Common.git 66bc4afdee4cc3160f59a1145abee0235b2e64fb
hole knx https://github.com/OpenKNX/knx.git 8e4c5bc5c55bc7bc07711992d7794478f3e40797
hole OFM-ConfigTransfer https://github.com/OpenKNX/OFM-ConfigTransfer.git eca697757acbb38787d5c8e3de1a859e873fd4a9
hole OFM-ClimateControl https://github.com/OpenKNX/OFM-ClimateControl.git 0b1b82a
# KNX-Stack: Endlosschleife und Neustartschleife, wenn das erste Objekt ohne Gruppenadresse sendet (in OpenKNX ab September 2026 behoben, noch nicht im Release)
grep -q "half-open" knx/src/knx/association_table_object.cpp || git -C knx apply ../../scripts/knx.patch
cd .. && python3 scripts/klima_einbinden.py
