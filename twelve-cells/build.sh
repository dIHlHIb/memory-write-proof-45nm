#!/bin/sh
set -eu
: "${BUILD:?absolute private build directory}"
python3 -B identity.py
python3 -B errors.py
for f in "${@}"; do
    case "$f" in
        oracle|search) ;;
        challenge) python3 -B second.py ;;
        *) exit 1 ;;
    esac
    "${CXX:-c++}" -std=c++17 -O3 -fno-fast-math -ffp-contract=off -fPIC -shared -I"$BUILD" -I. "$f.cpp" -o "$BUILD/$f.so"
done
