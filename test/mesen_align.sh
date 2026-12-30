#!/usr/bin/env bash
# LONG RUN (MEDIUM, ~3.5 min a run). Mesen against itself: the same buttons with another CPU/PPU alignment at power-on, as on a
# real console. Shows how early a record may part without any fault.  bash test/mesen_align.sh INPUT FRAMES RUNS
set -uo pipefail
cd "$(dirname "$0")/.."; H=$PWD/test/qrun/align; M=$HOME/emu/Mesen2; L=$M/InteropDLL/obj.linux-x64; mkdir -p $H
sed 's/	SetNesConfig(nc);/	nc.RandomizeCpuPpuAlignment = getenv("ALIGN") != nullptr;\n	SetNesConfig(nc);/' ~/ff1-work/harness/mesenh.cpp > $H/mesenh.cpp
nice -n 15 g++ -std=c++17 -O1 -w -I$M -I$M/Core $H/mesenh.cpp $L/MesenCore.so -Wl,-rpath,$L -o $H/mesenh || exit 1
for i in $(seq 0 $3); do O=$H/r$i; mkdir -p $O/home/Saves $O/home/Firmware; A=ALIGN=1; [ $i = 0 ] && A=USUAL=1
  env $A MESENH_LOG=1 OUT=$O INPUT=$1 SHOT_EVERY=1000000 END=$2 GOD=1 RAMLOG=1 nice -n 15 $H/mesenh $O/home "$(ls ~/gq2-roms/*.nes)" test/oracle_nes.lua 900 > $O/run.log 2>&1
  grep -h -i alignment $O/run.log | head -1; done
python3 - $H $3 << 'P'
import sys
R = [[l.split()[:5] for l in open('%s/r%d/ram.txt' % (sys.argv[1], i))] for i in range(int(sys.argv[2]) + 1)]
for i in range(1, len(R)):
    bad = [f + 1 for f in range(5, len(R[0])) if R[i][f] != R[0][f]]
    last = next((f for f in bad if sum(a != b for a, b in zip(R[i][f-1:f+119], R[0][f-1:f+119])) > 100), None)
    print('run', i, 'against the usual one:', len(bad), 'frames differ, lasting from', last)
P
