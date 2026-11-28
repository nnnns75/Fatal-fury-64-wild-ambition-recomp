#!/usr/bin/env python3
"""
Extrait de TES zips MAME les fichiers dont le portage a besoin, dans <fork>/roms/fatfurwa et <fork>/roms/hng64.

    python3 unpack_roms_fatfurwa.py --fork ~/FatalFuryRecomp-repo --game fatfurwa.zip --bios hng64.zip

Les fichiers sont retrouves par taille et CRC-32 (pas par nom: un set MAME range les textures identiques sous un seul
nom, ex. 006tx01a.13 pour 006tx01a.1), puis ecrits sous le nom canonique que le moteur attend. Les CRC sont ceux du set fatfurwa de MAME (releves sur un dump valide, a confirmer):
si l'un differe, le script s'arrete (autre revision du jeu). Rien de ce qui est ecrit ici ne doit etre publie.
"""
import argparse
import os
import sys
import zipfile
import zlib

GAME_ROMS = [   # (nom, taille, CRC-32) du set MAME fatfurwa (ROM_START( fatfurwa ) de hng64.cpp); textures: 1 copie sur 4 (identiques)
    ("006pr01a.81", 0x400000, 0x3830EFA1),
    ("006pr02a.82", 0x400000, 0x8D5DE84E),
    ("006pr03a.83", 0x400000, 0xC811B458),
    ("006pr04a.84", 0x400000, 0xDE708D6C),
    ("006sc01a.97", 0x800000, 0xF13DFFAD),
    ("006sc02a.99", 0x800000, 0xBE79D42A),
    ("006sc05a.98", 0x800000, 0x0487297B),
    ("006sc06a.100", 0x800000, 0x34A76C31),
    ("006sc03a.101", 0x800000, 0x16918B73),
    ("006sc04a.103", 0x800000, 0x9B63CD98),
    ("006sc07a.102", 0x800000, 0x7A1C371E),
    ("006sc08a.104", 0x800000, 0x88232ADE),
    ("006sp01a.105", 0x800000, 0x087B8C49),
    ("006sp02a.109", 0x800000, 0xDA28631E),
    ("006sp03a.113", 0x800000, 0xBB87B55B),
    ("006sp04a.117", 0x800000, 0x2367A536),
    ("006sp05a.106", 0x800000, 0x0EB8FD06),
    ("006sp06a.110", 0x800000, 0xDCCC3F75),
    ("006sp07a.114", 0x800000, 0xCD7BAA1B),
    ("006sp08a.118", 0x800000, 0x9C3044AC),
    ("006tx01a.1", 0x400000, 0xAB4C1747),
    ("006tx02a.2", 0x400000, 0x7854A229),
    ("006tx03a.3", 0x400000, 0x94EDFBD1),
    ("006tx04a.4", 0x400000, 0x82D61652),
    ("006vt01a.17", 0x400000, 0x5C20ED4C),
    ("006vt02a.18", 0x400000, 0x150EB717),
    ("006vt03a.19", 0x400000, 0x021CFCAF),
    ("006sd01a.77", 0x400000, 0x790EFB6D),
    ("006sd02a.78", 0x400000, 0xF7F020C7),
    ("006sd03a.79", 0x400000, 0x1A678084),
    ("006sd04a.80", 0x400000, 0x3C280A5C),
    ("default_nvram_japan", 0x4000, 0x1F618D44),
    ("default_nvram_usa", 0x4000, 0xF139F4A5),
    ("default_nvram_others", 0x4000, 0xBF1C3E4A),
    ("default_nvram_korea", 0x4000, 0xE8FB68DF),
]

SYSTEM_ROMS = [   # (nom, taille, CRC-32, obligatoire) comme tools/install/build_from_rom.py de ReBuriki
    ("brom1.bin", 0x80000, 0xA30DD3DE, True),          # BIOS Japon (le code du jeu a ete lu avec celui-ci)
    ("tmp87ph40an.bin", 0x8000, 0xB70DF21F, True),     # microcontroleur de la carte d'E/S
    ("bios_us.bin", 0x80000, 0xAB5948D6, False),
    ("bios_export.bin", 0x80000, 0xBBF07EC6, False),
    ("bios_korea.bin", 0x80000, 0xAC953E2E, False),
]


def index(path):
    try:
        z = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile) as e:
        sys.exit(f"erreur: {path} illisible ({e})")
    return z, {(i.file_size, i.CRC): i for i in z.infolist() if not i.is_dir()}


def extract(z, info, out, crc):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    c = 0
    with z.open(info) as s, open(out, "wb") as d:
        while True:
            b = s.read(1 << 20)
            if not b:
                break
            c = zlib.crc32(b, c)
            d.write(b)
    if c != crc:
        sys.exit(f"erreur: {os.path.basename(out)} est corrompu dans le zip")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fork", required=True)
    ap.add_argument("--game", required=True)
    ap.add_argument("--bios", required=True)
    a = ap.parse_args()
    gz, gi = index(a.game)
    bz, bi = index(a.bios)
    missing = [n for n, s, c in GAME_ROMS if (s, c) not in gi]
    if missing:
        sys.exit(f"erreur: {len(missing)} fichier(s) manquants ou differents dans {os.path.basename(a.game)}: "
                 + ", ".join(missing[:6]) + (" ..." if len(missing) > 6 else ""))
    miss = [n for n, s, c, req in SYSTEM_ROMS if req and (s, c) not in bi]
    if miss:
        sys.exit(f"erreur: {os.path.basename(a.bios)} ne contient pas: {', '.join(miss)}")
    for n, s, c in GAME_ROMS:
        extract(gz, gi[(s, c)], os.path.join(a.fork, "roms", "fatfurwa", n), c)
    for n, s, c, req in SYSTEM_ROMS:
        if (s, c) in bi:
            extract(bz, bi[(s, c)], os.path.join(a.fork, "roms", "hng64", n), c)
        else:
            print(f"note: {n} absent (region de repli: Japon)")
    print(f"OK: {len(GAME_ROMS)} fichiers du jeu et le BIOS dans {os.path.join(a.fork, 'roms')}")


if __name__ == "__main__":
    main()
