#!/bin/bash
# build.sh [samples] : layout -> light bake -> game files. PY = python with numpy + pillow
cd "$(dirname "$0")"; T=${TMP_DIR:-/tmp/westbrook}; mkdir -p $T; PY=${PY:-python3}
$PY town.py $T/raw.npz ../../game/assets/westbrook/map.json && blender -b -P bake.py -- $T/raw.npz $T/light.npz ${1:-48} 2>&1 | grep -E "BAKED|Error" && $PY export.py $T/raw.npz $T/light.npz ../../game/assets/westbrook/
