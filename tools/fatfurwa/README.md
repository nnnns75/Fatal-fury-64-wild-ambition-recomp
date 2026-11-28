# Fatal Fury: Wild Ambition (fatfurwa): kit

1. `python3 tools/fatfurwa/unpack_roms_fatfurwa.py --fork . --game fatfurwa.zip --bios hng64.zip`
2. `python3.11 tools/fatfurwa/translate_fatfurwa.py --fork . --game fatfurwa.zip --n64recomp ~/N64Recomp`
   (runs `extract_fatfurwa.py`, then N64Recomp)
3. `python3.11 tools/fatfurwa/build_fatfurwa_linux.py --fork . --n64recomp ~/N64Recomp`
4. `wine build/fatalfuryrecomp.exe --roms roms`

Memory map and the functions rewritten by hand: [../../docs/BOOT_PLAN_fatfurwa.md](../../docs/BOOT_PLAN_fatfurwa.md).
`functions_bios.txt` holds addresses only (function boundaries of the BIOS service block, from ReBuriki, MIT).
