#!/usr/bin/env bash
# LONG RUN (MEDIUM). Builds the headless GQ2 with src/gq2_extras.c and checks God mode in the recomp:
# off = the same per-frame hashes as the build without that file; on = no life lost, also after forced deaths.
set -uo pipefail
cd "$(dirname "$0")/.."
ROM=$(ls ~/gq2-roms/*.nes | head -1); B=build-god; O=test/cov; mkdir -p $O; F=10700
nice -n 15 cmake -S . -B $B -DCMAKE_BUILD_TYPE=Release -DNESRECOMP_HEADLESS=ON -DNESRECOMP_ROM="$ROM" > $O/god_configure.log 2>&1 || { tail -20 $O/god_configure.log; exit 1; }
nice -n 15 cmake --build $B --target GargoylesQuest2Recomp -j2 > $O/god_build.log 2>&1 || { grep -E 'error|Error' $O/god_build.log | head; tail -15 $O/god_build.log; exit 1; }
X=$(find $B -maxdepth 3 -type f -name GargoylesQuest2Recomp | head -1); echo "built $X"
run() { local n=$1 i=$2; shift 2; local s=$(date +%s%N); nice -n 15 $X "$ROM" --input $i --frames $F --hash-out $O/$n.hash --screenshot $O/$n.png --life-log "$@" > $O/$n.log 2>&1 || echo "$n EXIT $?"
  echo "== $n: $(( ($(date +%s%N)-s)/1000000 )) ms"; grep life-log $O/$n.log | sed 's/.*life-log//' | tail -n +3 | head -${LINES_MAX:-14}; }
run god_off test/stage1.input; run god_on test/stage1.input --god-mode
run die_off test/stage1_die.input; run die_on test/stage1_die.input --god-mode
cmp $O/god_off.hash $O/stage1.native.hash && echo "off = build without God mode, every frame"
