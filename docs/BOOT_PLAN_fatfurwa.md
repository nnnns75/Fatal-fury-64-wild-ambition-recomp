# Fatal Fury: Wild Ambition (fatfurwa): boot layout

Decoded from the ROM itself (`analyze_hng64_game.py --list 0x8000 90`, cart header at ROM 0x50), cross-checked with
the `jal`-target statistics (74 % of the call targets land on function starts with this mapping, the best of the
candidate bases). Unlike the two Samurai Shodown games, this one loads like Buriki One: **one block**, no startup stub
at ROM 0x200.

## Cart header and the BIOS

| Header | Value | Meaning |
|---|---|---|
| +0x50 | 0x04008000 | source: cart ROM 0x8000 |
| +0x54 | 0x00008000 | destination: RAM 0x8000 (KSEG0 0x80008000) |
| +0x58 | 0x00100000 | length in words (4 MB) |
| +0x5C | 0x80008000 | entry point |

The BIOS also copies its service block (BIOS 0x8000-0xBFFF) to RAM 0x80004000. The runtime does both in `hw_boot()`.

## crt0 (ROM 0x8000, function func_80008000)

- sp = 0x80008000 - 40, **gp = 0x800915D0**.
- calls func_800080A0 (a `jr ra` stub), copies 0x200 bytes from 0x800080B0 to 0x80000180 (the general exception vector:
  the exception handler is func_800080B0), zero-fills 0x80099D10 .. +0x784A0, then calls **main = func_80039DAC**.
- Code ends at 0x80076898 (last `jr ra` at 0x80076890). A byte table follows (0x800768A0, used by the random number
  function). Data around gp, up to 0x80099D10, is part of the image N64Recomp reads (so it finds jump tables).

## Exception handler

func_800080B0 saves registers, reads Cause: for an interrupt (code 0) it calls **func_80008CA0**, which reads the IRQ
level word at 0xBF701104 and jumps through the handler table at 0x80000400. That dispatcher is ordinary code, so
`hw_events()` calls it directly (after making the same 0x48 + 0x18 byte stack room the vector makes), as ReBuriki does with its own.

## Functions rewritten by hand (`recomp/runtime/kernel_fatfurwa.cpp`)

| Function | What it does |
|---|---|
| 800080B0 | exception handler (aborts if called) |
| 800085A0 | the game's crash screen (aborts if called) |
| 80009BF0 | TLB write: a0 index, a1 page mask, a2 EntryHi, a3 even page, [sp+0x10] odd page |
| 80009CC0 | random number from Count (table at 0x800768A0) |
| 800083A0, 800083D4, 80008450, 80008494, 800084BC | cache routines: nothing to do without caches |
| BIOS 9FC08100, 9FC09300 | TLB write; four TLB pairs and the framebuffer control bytes |
| BIOS 9FC09B04, 9FC09B24 | cache mode / flush |
| BIOS 9FC09A3C, 9FC09C50 | link-board (network option) access and debug queue: no link board here |

The game reaches BIOS services through a pointer table at 0x80004000 (offsets used: 0x4C, 0x5C, 0x68, 0x6C, 0x80);
`get_function()` maps 0x80004000 / 0xA0004000 onto the BIOS ROM copy at 0x9FC08000 (stubs.cpp).

## ROM layout (MAME ROM_START( fatfurwa ))

- Program: two pairs, 2 x 8 MB (`006pr01a.81`+`006pr02a.82` at 0, `006pr03a.83`+`006pr04a.84` at 0x800000).
- Scroll tiles 64 MB: sc01/sc02 at 0, sc05/sc06 at 0x1000000, sc03/sc04 at 0x2000000, sc07/sc08 at 0x3000000.
- Sprites 64 MB: sp01-04 (8 MB each) at 0, sp05-08 at 0x2000000, interleaved by 4.
- Textures `006tx01a.1` to `006tx04a.4` (the first of the four identical copies), vertices `006vt01a.17`-`19` (three chips),
  sound `006sd01a.77`-`80` (4 x 4 MB).
- Save memory: the game does not set it up itself; MAME ships `default_nvram_<region>` (16 KB), loaded at start.

## Status

Translation with N64Recomp: 1275 functions, no errors, 13 C files. Kernel replacements pass `tests/test_kernel_fatfurwa.cpp`.
The first build and boot on hardware are still to do.

## Lessons carried over from the other two games

- The vblank status register 0x20208048 must read 0xFFFFFFFF during vblank, or the palettes never load.
- A full-size 512 x 448 projection window shifted vertically is an off-centre frustum, not a viewport (video3d.cpp).
- `lwu` needs `MEM_WU` (hw_mem.h, recomp_mem_section.txt).
