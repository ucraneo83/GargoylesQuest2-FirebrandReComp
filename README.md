# Gargoyle's Quest II ReComp (FirebrandReComp - NES entry)

A native-PC static recompilation of **Gargoyle's Quest II: The Demon Darkness**
(NES, 1992), built on the `nesrecomp` framework. Second entry in the
**FirebrandReComp** collection (Red Arremer / Firebrand trilogy: Demon's Crest
(SNES), this game, and Gargoyle's Quest (GB)).

> Status: **in development (about 45 %), not a playable release.** Windows and
> Steam Deck builds can be made and start with a settings menu that works with a
> controller, including a God mode for testing and reduced flashing (both off by
> default). The Windows build has **not been run on Windows**, nor the other on a
> Steam Deck. The first part of the game, up to the first bosses, was played by
> script on the recompiled game; 149 pictures, one every two seconds over the
> first five minutes, match the emulator Mesen. A script plays the whole game on an emulator; carrying that
> over to the recompiled game is in progress. Still missing: button remapping
> inside the game, packaged downloads, the Android version, and a check of the
> sound and of the later stages.

## AI disclosure

What this project adds was written with Claude, an AI model from Anthropic, under the maintainer's supervision.

## Firm model - you supply your own ROM

This project ships **no game data, ever**. No ROM, no generated C, no assets
derived from the cartridge are included or distributed. You provide your own
legally obtained copy of the USA cartridge. Today the ROM is recompiled on your
machine when you build from source (see below); doing this at first run of a
finished program is the plan, not something that exists yet.

Supported revision: **Gargoyle's Quest II (USA)**, iNES mapper 4 (MMC3),
PRG-ROM 128 KiB, CHR-ROM 128 KiB, password save (no battery).
SHA-1 `d8c3c56dd45fd9c6b944b079b6ae366e4b6fc4bc`, CRC32 (no header) `F0E9971B`.
See `rom_identity.txt`.

## Building

Requires the two framework submodules:

```sh
git submodule update --init --recursive
cmake -S . -B build -DNESRECOMP_ROM="/path/to/Gargoyle's Quest II (USA).nes"
cmake --build build --config Release --parallel
```

The recompiler translates the 6502 machine code to C at configure time and
writes it into the build tree (never into the repo).

## What this project adds, and what it builds on

All code that **this project adds** - the project configuration, the native
enhancement layer, and any title-specific bring-up hooks - was built with
**Claude, from Anthropic, under the maintainer's supervision.**

It builds on third-party frameworks, used under their own licences and
respected, not re-licensed:

- [`nesrecomp`](https://github.com/mstan/nesrecomp) - NES static recompiler -
  **PolyForm Noncommercial 1.0.0**
- [`recomp-ui`](https://github.com/RetroPortingToolKit/recomp-ui) - shared
  launcher - **MIT**

Pinned commits are in `framework_pins.txt`. This project carries the same
PolyForm Noncommercial 1.0.0 licence (see `LICENSE`): **noncommercial use only.**
No Capcom game ROM, game data, or copyrighted asset is included; the original
game and its data remain the property of their rights holders.
