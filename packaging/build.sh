#!/usr/bin/env bash
# LONG RUN (MEDIUM). Windowed programs that hold no code generated from the ROM.
#   packaging/build.sh deck   -> build-deck/   Steam Deck / Linux
#   packaging/build.sh check  -> build-check/  the deck program plus its debug port, for test/window_check.py; never handed out
#   packaging/build.sh win    -> build-win/    Windows, cross-built with llvm-mingw (needs build-deck's NESRecomp)
# Settings after Quintet Recomp's tests/rc1.sh and tests/win1.sh.
set -euo pipefail
cd "$(dirname "$0")/.."; P=$PWD; ROM=$(ls ~/gq2-roms/*.nes | head -1); REV=$(git rev-parse --short HEAD); W=$HOME/quintet/tools/win
A=(-DCMAKE_BUILD_TYPE=Release -DNESRECOMP_BUILD_PROFILE=release -DGQ2_NO_GAME_CODE=ON "-DNESRECOMP_ROM=$ROM" "-DNESRECOMP_BUILD_REVISION=$REV" "-DNESRECOMP_GAME_VERSION=${GQ2_VERSION:-build 1}")
case $1 in
deck|check) B=build-$1; T=OFF; [ $1 = check ] && T=ON
      nice -n 15 cmake -S . -B $B -G Ninja "${A[@]}" -DNESRECOMP_DEBUG_TCP=$T "-DCMAKE_C_FLAGS=-include $P/packaging/glibc_compat.h" "-DCMAKE_CXX_FLAGS=-include $P/packaging/glibc_compat.h" "-DCMAKE_EXE_LINKER_FLAGS=-static-libgcc"
      nice -n 15 ninja -C $B -j2 GargoylesQuest2Recomp; X=$B/GargoylesQuest2Recomp
      for v in GLIBC GLIBCXX CXXABI; do echo "$v $(objdump -T $X | grep -oE "${v}_[0-9.]+" | sort -Vu | tail -1)"; done; 
      M=$(objdump -T $X | grep -oE "GLIBC_[0-9.]+" | sort -Vu | tail -1); M=${M#GLIBC_}
      [ "$(printf '%s\n2.35\n' $M | sort -V | tail -1)" = 2.35 ] || { echo "STOP: asks for glibc $M, the limit is 2.35"; exit 1; }
      objdump -p $X | grep NEEDED;;
win)  # -include system_error: the engine's worker.cpp uses it without including it
      nice -n 15 cmake -S . -B build-win -G Ninja "${A[@]}" -DCMAKE_TOOLCHAIN_FILE=$W/toolchain.cmake -DCMAKE_PREFIX_PATH=$W/sdl2 "-DCMAKE_CXX_FLAGS=-include system_error" -DCMAKE_EXE_LINKER_FLAGS=-static "-DNESRECOMP_HOST_COMPILER=$P/build-deck/nesrecomp-host/NESRecomp"
      nice -n 15 ninja -C build-win -j2 GargoylesQuest2Recomp; ls -la build-win/*.exe build-win/*.dll;;
esac
