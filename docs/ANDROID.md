# Android APK: controller requirement

Requirement: the APK must have controller support and key remapping. An APK without it is not finished.

Must hold on Android:
1. A physical controller works in the game AND in the menus as soon as it is connected, with sane default buttons.
2. Every game button (A, B, Select, Start, the four directions) can be remapped in the options, with the controller alone.
3. The choice is saved and still there after closing and reopening the app.
4. The controller may be connected or disconnected while playing.

What the framework has (read in the source, not yet tried on Android):
- `nesrecomp/runner/cyc/cyc_input.c`: a pad per player by default; bindings by SDL controller names in
  `config.ini`, `[Gamepad.PlayerN]` and `[Gamepad.Shortcuts]`.
- `nesrecomp/runner/cyc/cyc_ui_launcher.c`, recomp-ui: the screen that edits those bindings (`player_pad_bind`).

To check when the APK is built: `config.ini` is written to the app's own folder; the binding screen works with a pad
only; points 1-4. Until it has been run on a device, say "not run on a real Android device".


# Android APK: ROM as it is or inside a zip

Requirement: the APK accepts the ROM as it is or inside a zip. Must hold:
1. Android's file picker takes the .nes file or a .zip; in a zip every entry is tried, whatever its name or folder.
2. The ROM is recognised by checksum, never by file name. NES files carry a 16-byte iNES header that differs between
   copies, so check the content after the header: CRC32 F0E9971B, 262,144 bytes (`rom_identity.txt`). Accept it with or
   without a header and store it with the header listed there (whole file then CRC32 4B507521).
3. A wrong file, a zip without the ROM or an oversized file gives a clear message, and the player can choose again.
4. The app contains no game data; the ROM is copied into the app's own folder.

Reference: QuintetRecomp `android/app/src/main/java/io/github/ucraneo83/quintet/PickRom.java` (ours, PolyForm
Noncommercial, as this project). It skips a 512-byte SNES copier header: here that becomes the 16-byte iNES header.
To test: .nes, zip, zip with a folder and other files, headerless, different header bytes, wrong ROM, damaged zip.
