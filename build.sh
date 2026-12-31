#!/bin/sh
set -eu
: "${BUILD:?private directory}"
compile() {
  "${CXX:-c++}" -std=c++17 -O3 -fno-fast-math -ffp-contract=off -fPIC -shared -I"$BUILD" -Imodel "$1.cpp" -o "$BUILD/$1.so"
}
python3 -B term.py
python3 -B model/errors.py
for f in "$@"; do
 if [ "$f" = jac ]; then
    python3 -B jac.py
    "${CXX:-c++}" -std=c++17 -O3 -ffp-contract=off -fno-fast-math -I"$BUILD" jac.cpp -o "$BUILD/jac"
    continue
 fi
 case "$f" in
  sim|sample) python3 -B prepare.py ;;
 esac
 compile "$f"
done
