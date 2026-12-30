#!/usr/bin/env bash
# GQ2 Mesen-oracle diff. HEAVY (recomp run + mesenh).
# Runs the recomp and the Mesen oracle on the SAME input script, then diffs frames.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
ROM="${1:-$(ls "$HOME"/gq2-roms/*.nes 2>/dev/null | head -1)}"
MESENH="${MESENH:-$HOME/ff1-work/harness/mesenh}"
MHOME="${MHOME:-$HOME/emu/home}"
IN="$REPO/test/advance.input"
RD="$REPO/test/recomp"; MD="$REPO/test/mesen"; DD="$REPO/test/diff"
rm -rf "$RD" "$MD" "$DD"; mkdir -p "$RD" "$MD" "$DD"
[ -n "$ROM" ] || { echo "no ROM in ~/gq2-roms"; exit 1; }
echo "ROM: $ROM"

BIN="$(find "$REPO/build-cycle" -maxdepth 3 -type f -name nes_game 2>/dev/null | head -1)"
if [ -z "$BIN" ]; then echo "no nes_game binary; run scripts/dev_build.sh first "; exit 1; fi

echo "=== recomp: $BIN ==="
nice -n 15 "$BIN" "$ROM" --input "$IN" --frames 3000 --shot-every 60 \
  --screenshot "$RD/r.png" --hash-out "$RD/hashes.txt" > "$RD/run.log" 2>&1
echo "recomp exit=$?  frames shot: $(ls "$RD"/r_*.png 2>/dev/null | wc -l)"
grep -E "HR_board|HR_frames|mode=|native_pct|irq" "$RD/run.log" | tail -8

echo "=== Mesen oracle: $MESENH ==="
OUT="$MD" INPUT="$IN" SHOT_EVERY=60 END=3000 \
  nice -n 15 "$MESENH" "$MHOME" "$ROM" "$REPO/test/oracle_nes.lua" 180 > "$MD/mesen.log" 2>&1
echo "mesen exit=$?  frames shot: $(ls "$MD"/m*.png 2>/dev/null | wc -l)"
tail -4 "$MD/oracle_log.txt" 2>/dev/null

echo "=== diff ==="
python3 "$REPO/test/compare.py" "$RD" "$MD" "$DD"
echo "contact sheet: $DD/diff_sheet.png"
