#!/bin/sh
# Rebuild one city and its light: bake.sh westbrook|miami|losangeles [samples: 24 for a look, 200 to keep]
# Needs Blender 4 and Python with numpy + Pillow. PY and BLENDER can point at other copies.
set -e
cd "$(dirname "$0")"; T=$(mktemp -d); O=../../game/assets/$1; case $1 in westbrook) S=town ;; *) S=$1 ;; esac
${PY:-python3} $S.py "$T/raw.npz" $O/map.json
${BLENDER:-blender} -b -P bake.py -- "$T/raw.npz" "$T/light.npz" ${2:-24} | grep -E "BAKED|Error"
${PY:-python3} export.py "$T/raw.npz" "$T/light.npz" $O/; rm -r "$T"
