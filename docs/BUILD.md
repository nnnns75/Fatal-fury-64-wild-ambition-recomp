# Building FatalFuryRecomp (Fatal Fury: Wild Ambition)

You build the game yourself, from ROM sets you own. Nothing below downloads or contains game data.

Tested on: Ubuntu 22.04 (a distrobox container on a Steam Deck works), Python 3.11, then run with Wine.
The compiled program is a Windows `.exe` (cross-compiled with llvm-mingw), so it also runs on Windows or with Proton.

## What you need

- `fatfurwa.zip` and `hng64.zip` (MAME names; the unpack step finds files by checksum). `hng64.zip` must include
  `tmp87ph40an.bin` (the I/O board firmware).
- Ubuntu 22.04 with: `git cmake build-essential python3.11 curl xz-utils` (and, to test, `wine xvfb`).
- [N64Recomp](https://github.com/N64Recomp/N64Recomp) at commit `598ce20` (the version these scripts were tested
  with), built once:

```bash
git clone https://github.com/N64Recomp/N64Recomp ~/N64Recomp
cd ~/N64Recomp && git checkout 598ce20 && git submodule update --init --recursive
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build -j
ls build/N64Recomp          # must exist
```

## Steps

Run these from the repository folder (called `$REPO` here). Each command stops with a message if something is
wrong, and nothing is written half-way.

```bash
cd $REPO

# 1. take the files the port needs out of your ROM zips -> roms/fatfurwa and roms/hng64
python3 tools/fatfurwa/unpack_roms_fatfurwa.py --fork . --game ~/fatfurwa.zip --bios ~/hng64.zip

# 2. translate the game's program to C (recomp/generated/, work/): derived from your ROM, never publish
python3.11 tools/fatfurwa/translate_fatfurwa.py --fork . --game ~/fatfurwa.zip --n64recomp ~/N64Recomp

# 3. compile -> build/fatalfuryrecomp.exe  (downloads llvm-mingw once into ~/llvm-mingw, about 200 MB)
python3.11 tools/fatfurwa/build_fatfurwa_linux.py --fork . --n64recomp ~/N64Recomp
```

The first build takes 10 to 30 minutes; a rebuild after changing one `.cpp` file is quick. If you update a runtime
file that an older build had replaced (for example a renamed `kernel_*.cpp`), delete the stale object in `build/obj/`.

## Run

```bash
export WINEPREFIX=$HOME/.wine-fatfur WINEDEBUG=-all
wine build/fatalfuryrecomp.exe --roms roms --scale 2                       # window
xvfb-run -a wine build/fatalfuryrecomp.exe --headless --no-sound --frames 6500 --roms roms \
    --dump-dir frames --dump-frames 2000,6000 \
    --input-script "1800=coin1;1804=;2100=p1start;2104=;2400=p1start;2404=;2700=p1start;2704="   # no screen
```

Options are listed at the top of `recomp/runtime/main.cpp`. Settings, controls and the arcade save memory are kept
next to the program (`settings.ini`, `controls.ini`, `nvram.bin`).

**Steam / Steam Deck (Proton):** add `build/fatalfuryrecomp.exe` as a non-Steam game, force a Proton version, set the launch
options to `%command% --roms /full/path/to/roms --scale 2`, and choose the **Gamepad** controller template (with the
"keyboard and mouse" template Steam turns the pad into keys and only the D-pad works). The menu opens with View + Menu
(Back + Start) on the pad, `Esc` or `Tab` on a keyboard.

**Menu background:** put your own picture next to the program as `menu_art.png` (a real PNG or JPG; WebP is not
read). Do not commit it: it is not yours to redistribute.

## Notes on this game

- The memory map comes from the cart header and the ROM's startup code: [BOOT_PLAN_fatfurwa.md](BOOT_PLAN_fatfurwa.md).
  Nine game functions and six BIOS services use CPU control instructions the translator cannot handle (or are not
  needed here); they are listed in `tools/fatfurwa/fatfurwa.toml` and rewritten in `recomp/runtime/kernel_fatfurwa.cpp`
  (`tests/test_kernel_fatfurwa.cpp` checks them).
- Like Buriki One (and unlike the two Samurai Shodown games) this game keeps its program at 0x80008000 and calls BIOS
  services through a table at 0x80004000. `translate_fatfurwa.py` therefore also reads `roms/hng64/brom1.bin`.
- The game does not initialise its save memory itself: the runtime starts from the `default_nvram_<region>` file of the
  set (unpacked to `roms/fatfurwa`), until a `nvram.bin` exists.
- `tools/sections.py` is this game's section table (the ReBuriki one is not used).

## Debugging aids

Environment variables read by the runtime (see `recomp/runtime`): `BURIKI_LOGPOLY=<frame>` lists the 3D polygons drawn
in that frame (texture page, format, palette, screen box, texture coordinates); `BURIKI_LOGNV=1` lists every access to
the save memory; `BURIKI_RAMDUMP=<dir>:<frame>[,<frame>]` saves the 16 MB of RAM (the directory must exist);
`BURIKI_TEST_HOLD="900-915:coin,1100-1115:start"` holds buttons without a keyboard; `BURIKI_LOGVBL=1`, `BURIKI_LOG3D`,
`BURIKI_PROFILE`, `BURIKI_WATCH`. Headless runs take `--headless --no-sound --frames N --input-script "frame=coin1;frame=;..."
--dump-dir DIR --dump-frames a,b,c --wav FILE`.

## Windows

`translate_fatfurwa.py` runs on Windows too, but the compile step here is Linux cross-compilation. A native Windows
build and a `Setup.exe` like ReBuriki's still have to be adapted (ReBuriki's `tools/install` and
`tools/build_recomp.ps1` are the starting point).
