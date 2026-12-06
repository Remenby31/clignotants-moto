#!/bin/zsh
# Fichiers de fabrication JLCPCB pour une variante (avant | arriere) : panneau KiKit (attaches sur les PETITS côtés seulement,
# grands côtés détourés), puis Gerbers + nomenclature + positions au format JLC (kikit fab jlcpcb).
# Usage : ./hardware/pcb/fab.sh avant   puis   ./hardware/pcb/fab.sh arriere
set -e
V=${1:-avant}
cd "$(dirname "$0")"
KP=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
D=$V; P=clignotant_$V
OUT=fab/$V; rm -rf $OUT; mkdir -p $OUT
TXT="Clignotant moto v3 $(echo $V | tr a-z A-Z)"
PYTHONPATH=tools/pylib $KP -m kikit.ui panelize \
  --layout "grid; rows: 1; cols: 1; space: 2mm" \
  --tabs "fixed; width: 3mm; vcount: 0; hcount: 1" \
  --cuts "mousebites; drill: 0.5mm; spacing: 0.8mm; offset: 0mm" \
  --framing "frame; width: 5mm; space: 2mm; cuts: both" \
  --tooling "3hole; hoffset: 2.5mm; voffset: 2.5mm; size: 1.152mm" \
  --fiducials "3fid; hoffset: 5mm; voffset: 2.5mm; coppersize: 1mm; opening: 2mm" \
  --text "simple; text: $TXT; anchor: mt; voffset: 2.5mm; hjustify: center; vjustify: center" \
  --post "millradius: 1mm; refillzones: true" \
  $D/$P.kicad_pcb $OUT/panneau.kicad_pcb 2>&1 | grep -iv "debug\|assert\|swig" || true
PYTHONPATH=tools/pylib $KP -m kikit.ui fab jlcpcb --assembly --schematic $D/$P.kicad_sch --field LCSC \
  --nametemplate "clignotant-$V-{}" $OUT/panneau.kicad_pcb $OUT 2>&1 | grep -iv "debug\|assert\|swig" || true
ls -la $OUT
