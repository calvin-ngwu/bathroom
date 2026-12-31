#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
BLENDER=${BLENDER:-blender}
PYTHON=${PYTHON:-python3}
CXX=${CXX:-g++}
THREADS=${THREADS:-2}
EMBREE_INCLUDE_DIR=${EMBREE_INCLUDE_DIR:-/usr/include}
EMBREE_LIBRARY=${EMBREE_LIBRARY:--lembree4}

"$BLENDER" -b room.blend -t "$THREADS" --python-exit-code 1 -P export.py
"$PYTHON" prep.py 106
"$CXX" -O3 -ffast-math -fopenmp -I "$EMBREE_INCLUDE_DIR" light.cpp "$EMBREE_LIBRARY" -o solver
OMP_NUM_THREADS="$THREADS" ./solver "${BAKE_SAMPLES:-96}"
"$PYTHON" package.py
