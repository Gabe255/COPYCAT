#!/bin/sh
# Rebuild one city and its light, night and day: bake.sh westbrook|miami|losangeles [samples: 24 for a look, 200 to keep]
# Needs Blender 4 and Python with numpy + Pillow. PY and BLENDER can point at other copies.
set -e
cd "$(dirname "$0")"; T=$(mktemp -d); O=../../game/assets/$1; case $1 in westbrook) S=town ;; *) S=$1 ;; esac
${PY:-python3} $S.py "$T/raw.npz" $O/map.json
${BLENDER:-blender} -b -P bake.py -- "$T/raw.npz" "$T/light.npz" ${2:-24} | grep -E "BAKED|Error"
${PY:-python3} export.py "$T/raw.npz" "$T/light.npz" $O/
case $1 in westbrook) B="-92 -250 262 380" ;; miami) B="-112 -92 234 184" ;; *) B="-112 -92 220 184" ;; esac      # the "map" box in game/world/city.gd
${BLENDER:-blender} -b -P probes.py -- "$T/raw.npz" "$T/probes.npz" 48 $B | grep -E "PROBES|Error"
${PY:-python3} grade_probes.py "$T/raw.npz" "$T/probes.npz" $O/
if [ "$1" = westbrook ]; then                                          # the one with a clock
  ${PY:-python3} daylight.py split "$T/raw.npz" "$T/"
  for k in sky sun; do
    ${BLENDER:-blender} -b -P bake.py -- "$T/$k.npz" "$T/${k}_l.npz" ${2:-24} | grep -E "BAKED|Error"
    ${BLENDER:-blender} -b -P probes.py -- "$T/$k.npz" "$T/${k}_p.npz" 48 $B | grep -E "PROBES|Error"
  done
  ${PY:-python3} daylight.py add "$T/raw.npz" "$T/sky_l.npz" "$T/sun_l.npz" $O/block.glb
  ${PY:-python3} daylight.py probes "$T/raw.npz" "$T/sky_p.npz" "$T/sun_p.npz" $O/probes_day.png
fi
rm -r "$T"
