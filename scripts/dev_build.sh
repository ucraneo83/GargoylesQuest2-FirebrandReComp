#!/usr/bin/env bash
# Quick headless boot-test build of GQ2 (NES). Usage: scripts/dev_build.sh [ROM]
# Long run (regen+build = MEDIUM/HEAVY). Player supplies ROM.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
ENG="$REPO/nesrecomp"
ROM="${1:-$HOME/gq2-roms/Gargoyle's Quest II (USA).nes}"
BUILD="$REPO/build-cycle"
# force_cxx.cmake works around nesrecomp runner/cyc/project being project(...C)
# only (CXX enabled late) -> target_compile_features(cxx_std_17) fails on
# GCC15/CMake4. 
nice -n 15 cmake -S "$ENG/runner/cyc/project" -B "$BUILD" -G "Unix Makefiles" \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_PROJECT_NESRecompCycleGame_INCLUDE="$REPO/force_cxx.cmake" \
  -DNESRECOMP_ROM="$ROM" \
  -DNESRECOMP_GAME_CONFIG="$REPO/game.toml" \
  -DNESRECOMP_HEADLESS=ON || exit 1
nice -n 15 cmake --build "$BUILD" --config Release -j1 || exit 1
BIN="$(find "$BUILD" -maxdepth 3 -type f -name nes_game | head -1)"
echo "built: $BIN"
[ -n "$BIN" ] && nice -n 15 "$BIN" "$ROM" --frames 600 --screenshot "$REPO/boot.png" && ls -la "$REPO/boot.png"
