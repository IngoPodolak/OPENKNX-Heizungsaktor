# Holt die OpenKNX-Bibliotheken in den Ordner lib/ (Stand siehe dependencies.txt).
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..\lib")
function Hole($name, $url, $stand) {
    if (!(Test-Path $name)) { git clone -q $url $name }
    git -C $name fetch -q --tags
    git -C $name checkout -q $stand
    Write-Host "${name}: $stand"
}
Hole "OGM-Common" "https://github.com/OpenKNX/OGM-Common.git" "66bc4afdee4cc3160f59a1145abee0235b2e64fb"
Hole "knx" "https://github.com/OpenKNX/knx.git" "8e4c5bc5c55bc7bc07711992d7794478f3e40797"
Hole "OFM-ConfigTransfer" "https://github.com/OpenKNX/OFM-ConfigTransfer.git" "eca697757acbb38787d5c8e3de1a859e873fd4a9"
Hole "OFM-ClimateControl" "https://github.com/OpenKNX/OFM-ClimateControl.git" "0b1b82a"
# KNX-Stack: Endlosschleife und Neustartschleife, wenn das erste Objekt ohne Gruppenadresse sendet (in OpenKNX ab September 2026 behoben, noch nicht im Release)
if (!(Select-String -Quiet "half-open" "knx/src/knx/association_table_object.cpp")) { git -C knx apply ../../scripts/knx.patch }
Set-Location (Join-Path $PSScriptRoot "..")
python scripts/klima_einbinden.py
