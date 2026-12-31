#!/bin/sh
set -eu
: "${BUILD:?private directory}"
: "${LEAN:=lean}"
export LEAN_PATH="$BUILD"
"$LEAN" -j1 -o "$BUILD/Comparison.olean" Comparison.lean
"$LEAN" -j1 -o "$BUILD/Write.olean" Write.lean
"$LEAN" -j1 Vertex.lean
