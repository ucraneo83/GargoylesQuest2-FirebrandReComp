#!/usr/bin/env bash
# LONG RUN (MEDIUM). The recorded journey on MESEN (first reference): pictures every 120 frames and a memory line a
# frame, then compared with the recomp.   bash test/mesen_journey.sh test/journey_rc_06.input 23093
set -uo pipefail
cd "$(dirname "$0")/.."; I=$1; F=$2; O=$PWD/test/cov/mesen_$(basename $I .input); rm -rf $O; mkdir -p $O/home/Saves $O/home/Firmware
OUT=$O INPUT=$I SHOT_EVERY=120 END=$F GOD=1 RAMLOG=1 FULL=${FULL:-} nice -n 15 ~/ff1-work/harness/mesenh $O/home "$(ls ~/gq2-roms/*.nes)" test/oracle_nes.lua 900 > $O/run.log 2>&1; echo "mesen exit $?"; wc -l $O/ram.txt; ls $O/m*.png | wc -l
nice -n 15 python3 test/ramcmp.py $I $O $F | grep -v ^HR_
