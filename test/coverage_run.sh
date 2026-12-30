#!/usr/bin/env bash
# LONG RUN (MEDIUM). Builds nesrecomp's two hosts that need no generated code
# (cyc_interp = interpreter only, cyc_oracle = TriCNES) and runs every input file through
# recompiled / interpreter-only / TriCNES. Recompiled and interpreter must match line for line;
# TriCNES is compared by test/hashcmp.py ("hw" is never comparable, "trace" is a running hash).
#   bash test/coverage_run.sh FRAMES input...
set -uo pipefail
cd "$(dirname "$0")/.."
FR=$1; shift
ROM=$(ls ~/gq2-roms/*.nes | head -1); B=build-interp; O=test/cov; mkdir -p $O
if [ ! -x $B/cyc_interp ] || [ ! -x $B/cyc_oracle ]; then
  nice -n 15 cmake -S nesrecomp/runner/cyc -B $B -DCMAKE_BUILD_TYPE=Release > $O/configure.log 2>&1 || { tail -20 $O/configure.log; exit 1; }
  nice -n 15 cmake --build $B --target cyc_interp cyc_oracle -j1 > $O/build.log 2>&1 || { tail -20 $O/build.log; exit 1; }
fi
rc=0
for i in "$@"; do
  n=$(basename "$i" .input)
  for v in native interp tric; do
    case $v in native) x=build-cycle/nes_game;; interp) x=$B/cyc_interp;; tric) x=$B/cyc_oracle;; esac
    extra=; [ $v = native ] && { rm -f $O/$n.miss; extra="--miss-log $O/$n.miss"; }
    s=$SECONDS
    nice -n 15 $x "$ROM" --input "$i" --frames "$FR" --hash-out $O/$n.$v.hash --screenshot $O/$n.$v.png $extra > $O/$n.$v.log 2>&1 || { echo "$n $v: EXIT $?"; tail -3 $O/$n.$v.log; rc=1; }
    echo "$n $v: $((SECONDS-s)) s, $(wc -l < $O/$n.$v.hash) hash lines"
  done
  cmp -s $O/$n.native.hash $O/$n.interp.hash && echo "$n native = interp" || { echo "$n native DIFFERS from interp"; rc=1; }
  python3 -I test/hashcmp.py $O/$n.native.hash $O/$n.tric.hash || rc=1
  grep -h 'interpreted: ROM' $O/$n.native.log
done
exit $rc
