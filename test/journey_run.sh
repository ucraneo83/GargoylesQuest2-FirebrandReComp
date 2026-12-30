#!/usr/bin/env bash
# LONG RUN (MEDIUM, ~3 min). Plays test/journey_NN.input on the recompiled game with God mode on and takes a
# picture every 120 frames, for looking at:  bash test/journey_run.sh NN
set -uo pipefail
cd "$(dirname "$0")/.."; n=$1; O=test/cov/j$n; mkdir -p $O; I=test/journey_$n.input; F=$(tail -1 $I | cut -d' ' -f1)
nice -n 15 build-god/GargoylesQuest2Recomp "$(ls ~/gq2-roms/*.nes | head -1)" --input $I --frames $((F + 60)) --god-mode --life-log --shot-every 120 --screenshot $O/s.png > $O/log 2>&1; echo "exit $?"
grep -c 'life-log' $O/log; ls $O | head -3; ls $O | wc -l
