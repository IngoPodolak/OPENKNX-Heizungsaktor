#!/bin/bash
# render.sh <pcb> <layers> <out.png> [width]
kicad-cli pcb export svg --page-size-mode 2 --exclude-drawing-sheet --layers "$2" -o "${TMPDIR:-/tmp}/_r.svg" "$1" >/dev/null 2>&1
rsvg-convert -w ${4:-1800} -b white "${TMPDIR:-/tmp}/_r.svg" -o "$3"
