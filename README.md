<div align="center">

# FatalFuryRecomp

**Fatal Fury: Wild Ambition (Garou Densetsu: Wild Ambition), rebuilt as a native program.**<br>
An unofficial port of SNK's 1998 Hyper Neo Geo 64 arcade fighter, built from the arcade ROMs you own.

[Français](README.fr.md) · [Build guide](docs/BUILD.md) · [Status](#status) · [Credits](#credits-and-licences)

</div>

> [!IMPORTANT]
> FatalFuryRecomp does **not** include the game, and it never will. You need your own legally obtained copies of two
> arcade ROM sets, as MAME names them: `fatfurwa.zip` (Fatal Fury: Wild Ambition) and `hng64.zip` (the
> Hyper Neo Geo 64 system ROMs). The build steps translate the game's program on **your** machine. This repository
> holds only project code and open-source tools. Please do not upload the built program, `recomp/generated/`,
> `work/`, `roms/`, any ROM or any artwork from the game anywhere: they belong to SNK (the `.gitignore` already
> excludes them).

## What it is

Not an emulator: the arcade's MIPS program is translated to C with
[N64Recomp](https://github.com/N64Recomp/N64Recomp) and compiled together with a hand-written model of the
Hyper Neo Geo 64 hardware (video, 3D, sound, I/O board). It is the same approach as
[ReBuriki](https://github.com/QuietClubGames/ReBuriki) for Buriki One, which this project is based on. It is a
sibling of the ports of Samurai Shodown 64 (`sams64`) and Samurai Shodown 64 2: Warriors Rage (`sams64_2`), and
shares their runtime.

## Status

**Playable.** The game starts from the arcade BIOS, shows the intro and attract mode,
takes coins, reaches the character select and plays full fights with sound and music. Tested on a Steam Deck
(Wine in a container, and Proton through Steam) with keyboard and controller.

| Works | Still to do |
|---|---|
| ROM unpacking (checked against MAME's CRCs), startup code decoded, program translated to C by N64Recomp without errors | Hidden characters: how to unlock them is not found yet, so there is no unlock option |
| Hand-written replacements for the 9 game functions and 6 BIOS services that use CPU control instructions (`tests/` checks them) | Arcade settings (difficulty, free play, blood...): this game's save-memory addresses are not mapped, so the menu entries are inactive |
| Video (2D layers, 3D, stage backgrounds and floors split by the raster interrupt), sound and I/O board, region defaults for the save memory | Online play and "Unlock Silber" are Buriki One features: disabled. The Windows `Setup.exe` installer is not adapted |
| Interface renamed, four attack buttons on keyboard and controller | |

Only the `fatfurwa` set (MAME `006...` ROMs, rev. A) is supported. The other Hyper Neo Geo 64 titles and other
revisions are not. Findings about this game's hardware use are in [docs/NOTES-fatfurwa.md](docs/NOTES-fatfurwa.md).

## Build it

See **[docs/BUILD.md](docs/BUILD.md)**. In short: unpack your ROMs with `tools/fatfurwa/unpack_roms_fatfurwa.py`,
translate with `translate_fatfurwa.py`, compile with `build_fatfurwa_linux.py` (Linux, cross-compiling a Windows
program, tested under Ubuntu 22.04), then run it with Wine, Proton or on Windows.

## Controls (defaults)

Player 1: arrows, `Z X C V` = A B C D, `1` start, `5` coin. Player 2: `R F D G`, `A S Q W`, `2`, `6`.
`Esc` / `Tab` menu (on a pad: View + Menu together, i.e. Back + Start), `F11` full screen, `F9` enhanced / original graphics, `F2` arcade Test
menu, `9` Service. Xbox-style controllers work: the four attack buttons A B C D (light / medium / heavy slash, kick) are each remappable in the menu (Controls), with three ready-made layouts (X Y B A, A B X Y, X Y RB RT).

## Steam Deck

Add `build/fatalfuryrecomp.exe` as a non-Steam game, force a Proton version, set the launch options to
`%command% --roms /full/path/to/roms --scale 2` and choose the **Gamepad** controller template. With the desktop
"keyboard and mouse" template Steam turns the pad into keys, and only the D-pad works. See [docs/BUILD.md](docs/BUILD.md).

## How it was ported

To port another game the same way: **[docs/PORTING_GUIDE.md](docs/PORTING_GUIDE.md)** (step by step).

[docs/BOOT_PLAN_fatfurwa.md](docs/BOOT_PLAN_fatfurwa.md) records the boot layout decoded from the ROM's own startup
code, each problem met and its fix. [docs/NOTES-first-game-samurai-shodown-64.md](docs/NOTES-first-game-samurai-shodown-64.md)
holds the lessons from the first game (including the vblank status register that kept the palettes from loading),
and [docs/PORTING_MAP.md](docs/PORTING_MAP.md) lists what in ReBuriki is specific to Buriki One.

## Credits and licences

- [ReBuriki](https://github.com/QuietClubGames/ReBuriki) by QuietClubGames (MIT): the runtime, front end and build
  chain this project adapts.
- [MAME](https://www.mamedev.org/) (`hng64` driver and I/O board firmware wiring): LGPL-2.1+ / BSD-3-Clause parts
  ported to the runtime, see [LICENSE.md](LICENSE.md) and `licenses/`.
- [N64Recomp](https://github.com/N64Recomp/N64Recomp) (MIT) translates the MIPS code.
- ReLayer (MIT): front-end pieces used by ReBuriki.

Everything is unofficial and not affiliated with SNK. Samurai Shodown, Samurai Spirits and Hyper Neo Geo 64 belong
to their owners.
