#!/usr/bin/env python3
"""
Extraction du code de Fatal Fury: Wild Ambition (fatfurwa) a partir de TA ROM.

    python3 tools/fatfurwa/extract_fatfurwa.py --game ~/Downloads/fatfurwa.zip --bios roms/hng64/brom1.bin --out work

Carte memoire decodee de l'en-tete de la cartouche et du crt0 (ROM 0x8000), voir docs/BOOT_PLAN_fatfurwa.md.
Contrairement aux deux Samurai Shodown, le BIOS charge ici UN seul bloc: en-tete +0x50 = ROM 0x8000, +0x54 = RAM 0x8000,
+0x58 = 0x100000 mots, +0x5C = point d'entree 0x80008000 (le crt0 du jeu). Le script verifie d'abord des instructions a
des offsets fixes (sinon: autre revision).
Sorties dans --out:
  fatfurwa_image_80008000.bin  memoire du jeu 0x80008000-0x80099D10 (code + donnees) lue par N64Recomp
  fatfurwa_text_80008000.bin   code seul 0x80008000-0x80076898
  bios_9fc00000.bin            le BIOS (service routines recompilees depuis 0x9FC08000)
  functions_text.txt / functions_bios.txt / kernel_candidates.txt / segments.json
"""
import argparse, json, os, shutil, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analyze_hng64_game import JR_RA, be_words, classify_cop0, find_program_roms, interleave_be  # noqa: E402

HEADER = [(0x50, 0x04008000), (0x54, 0x00008000), (0x58, 0x00100000), (0x5C, 0x80008000)]
SANITY = HEADER + [(0x8000, 0x3C1D8001), (0x8004, 0x27BD8000), (0x8008, 0x3C1C8009), (0x800C, 0x279C15D0),
                   (0x8088, 0x0C00E76B), (0x80B0, 0x27BDFFB8), (0x8CA0, 0xAFBF0014), (0x9BF0, 0x40840000),
                   (0x9CC0, 0x400B4800)]
ROM_BASE, VRAM_BASE = 0x8000, 0x80008000
IMAGE_END = 0x80099D10            # debut de la zone mise a zero par le crt0 (0x80099D10, 0x784A0 octets)
CODE_LO, CODE_HI = 0x80008000, 0x80076898     # dernier 'jr ra' a 0x80076890 (+ delay slot); apres: tables (0x800768A0..)
SP, GP = 0x80008000 - 40, 0x800915D0
MAIN = 0x80039DAC                 # 'jal' a la fin du crt0 (0x80008088)
EXCEPTION_HANDLER = 0x800080B0    # copie en 0x80000180 par le crt0
EXTRA_STARTS = [VRAM_BASE, EXCEPTION_HANDLER, MAIN]


def fail(m):
    sys.exit("erreur: " + m)


def seeds(words, base, lo, hi, extra=()):
    n = len(words); st = set(extra)
    for i in range(n):
        if words[i] == JR_RA:
            j = i + 2
            while j < n and words[j] == 0:
                j += 1
            if j < n:
                st.add(base + j * 4)
    for w in words:
        if w >> 26 == 3:
            t = ((w & 0x3FFFFFF) << 2) | (base & 0xF0000000)
            if lo <= t < hi:
                st.add(t)
    st = sorted(x for x in st if lo <= x < hi)
    return [(s, st[k + 1] if k + 1 < len(st) else hi) for k, s in enumerate(st)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--game', required=True)
    ap.add_argument('--bios', required=True, help="roms/hng64/brom1.bin (cree par unpack_roms_fatfurwa.py)")
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    z = zipfile.ZipFile(os.path.expanduser(a.game))
    names = {os.path.basename(i.filename) for i in z.infolist()}
    for n in ('006pr01a.81', '006pr02a.82'):
        if n not in names:
            fail(f"{n} absent du zip (ce n'est pas le set fatfurwa)")
    be = interleave_be(z.read('006pr01a.81'), z.read('006pr02a.82'))
    bad = [(o, e, int.from_bytes(be[o:o + 4], 'big')) for o, e in SANITY if int.from_bytes(be[o:o + 4], 'big') != e]
    if bad:
        for o, e, g in bad[:6]:
            print(f"  ROM 0x{o:X}: attendu {e:08X}, trouve {g:08X}")
        fail("controle du demarrage en echec: ce n'est pas la ROM dont la carte a ete decodee")
    print(f"Controle du demarrage: {len(SANITY)}/{len(SANITY)} mots identiques.")
    bios = a.bios
    if not os.path.exists(bios):
        fail(f"BIOS introuvable: {bios} (lance d'abord unpack_roms_fatfurwa.py)")
    os.makedirs(a.out, exist_ok=True)
    shutil.copyfile(bios, os.path.join(a.out, 'bios_9fc00000.bin'))
    shutil.copyfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'functions_bios.txt'),
                    os.path.join(a.out, 'functions_bios.txt'))
    image = bytearray(be[ROM_BASE:ROM_BASE + (IMAGE_END - VRAM_BASE)])
    open(os.path.join(a.out, 'fatfurwa_image_%08X.bin' % VRAM_BASE), 'wb').write(image)
    text = bytes(image[CODE_LO - VRAM_BASE:CODE_HI - VRAM_BASE])
    open(os.path.join(a.out, 'fatfurwa_text_%08X.bin' % CODE_LO), 'wb').write(text)
    tw = be_words(text)
    ts = seeds(tw, CODE_LO, CODE_LO, CODE_HI, extra=EXTRA_STARTS)
    with open(os.path.join(a.out, 'functions_text.txt'), 'w') as f:
        for s, e in ts:
            f.write('%08x %08x\n' % (s, e))
    json.dump(dict(image=dict(rom=ROM_BASE, vram=VRAM_BASE, end=IMAGE_END), sp=SP, gp=GP, main=MAIN, entry=VRAM_BASE,
                   exception_handler=EXCEPTION_HANDLER, code=[CODE_LO, CODE_HI]),
              open(os.path.join(a.out, 'segments.json'), 'w'), indent=2)
    starts = [s for s, _ in ts]; kern = {}
    for i, w in enumerate(tw):
        c = classify_cop0(w) or ('cache' if w >> 26 == 0x2F else None)
        if c:
            va = CODE_LO + i * 4
            fs = max((s for s in starts if s <= va), default=None)
            kern.setdefault(fs, set()).add(c)
    with open(os.path.join(a.out, 'kernel_candidates.txt'), 'w') as f:
        for fs, ins in sorted(kern.items(), key=lambda kv: (kv[0] is None, kv[0])):
            f.write('%s: %s\n' % ('func_%08X' % fs if fs else '?', ', '.join(sorted(ins))))
    print(f"Code 0x{CODE_LO:08X}..0x{CODE_HI:08X}, image 0x{VRAM_BASE:08X}..0x{IMAGE_END:08X} ({len(image) >> 10} Ko)")
    print(f"main = 0x{MAIN:08X}: {'present' if MAIN in set(starts) else 'ABSENT'} parmi les graines")
    print(f"Fonctions (graines): {len(ts)}; candidates noyau: {len(kern)}")
    for fs, ins in sorted(kern.items(), key=lambda kv: (kv[0] is None, kv[0])):
        print(f"  {'func_%08X' % fs if fs else '?'}: {', '.join(sorted(ins))}")
    print(f"Ecrit dans {a.out}")


if __name__ == '__main__':
    main()
