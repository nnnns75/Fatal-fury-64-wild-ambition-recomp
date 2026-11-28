# Fatal Fury: Wild Ambition: what the port learned

Facts found while bringing this game up, so the next person does not have to find them again. Addresses are for
`fatfurwa` (MAME `006...`, rev. A) and were read from the game's own program and the MAME `hng64` driver.

## Boot

- Same shape as Buriki One: one program block at `0x80008000`, BIOS services reached through a table at `0x80004000`.
  Details in [BOOT_PLAN_fatfurwa.md](BOOT_PLAN_fatfurwa.md).
- The game needs the raster interrupt (level 1, bit 1 of the IRQ word at `0xBF701104`). Without it the "How to play"
  screen waits forever: its random-number loop runs at every vblank and never ends. The interrupt line comes from system
  register `0x100C` (two values written alternately; the first is used); MAME raises it at `position + 8`.

## Save memory (nvram, 16 KB at `0x1F800000`)

- The game copies `nvram + 0x2000 .. + 0x2A58` (662 words) to RAM `0x800E1360` at start, keeps working on the copy and
  writes it back (`func_800656E4`), with an XOR checksum of the first 661 words in the last word (`nvram + 0x2A54`).
  `func_8006565C` reads it back and checks the checksum.
- Known fields: `0x2030..` coin settings (`0x2032` free play), `0x2038..` credits and counters, `0x2050..` game options,
  13 counters at `0x20D8..0x2108` mirrored at `0x2244..0x2274` (bookkeeping), three 12-entry ranking tables from
  `0x24B4`, `0x2544`, `0x25D4`, and a 12-entry table at `0x29C4`.
- The game does not initialise this memory: the runtime starts from the `default_nvram_<region>` file of the set
  (japan / usa / korea / others, chosen from the BIOS file in use).
- Hidden characters: not found in this block. Their unlock is probably held in RAM state or in the select screen's own
  code. Open item.

## Stage backgrounds (solved)

- In a fight the 3D layer holds only the two fighters (about 520 triangles each) plus small effects. The scenery and the
  floor are **2D tilemap layers**.
- The game's raster interrupt rewrites the tilemap registers part-way down the picture (background layers above, floor
  below). MAME handles it by drawing up to the line where a video register changes (`update_partial` in `vregs_w`).
- `video.cpp` remembers the registers when the raster interrupt is raised (`video_raster_snapshot`) and draws the lines
  above the split with them (`run_layer_lines`). Before this, the picture was drawn with the end-of-frame registers and
  the floor and background showed as grey noise. Confirmed on a Steam Deck: the stages now display correctly.

## Other

- Controls: four attack buttons (A B C D), no separate guard button. The Steam desktop "keyboard and mouse" template
  turns the Steam Deck pad into keys, so launch through Steam with the Gamepad template.
- Sound works (checked by rendering a WAV: silent in the demo, as on the arcade by default, audio from the first coin).
