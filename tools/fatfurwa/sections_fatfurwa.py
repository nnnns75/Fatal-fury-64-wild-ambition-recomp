"""Sections a recompiler pour Fatal Fury: Wild Ambition (a copier sur tools/sections.py du fork).
Carte decodee de l'en-tete de la cartouche et du crt0 (docs/BOOT_PLAN_fatfurwa.md):
  .text  jeu (crt0, gestionnaire d'exceptions, code)  0x80008000..0x80076898   (ROM 0x8000..)
         l'image va jusqu'a 0x80099D10 (donnees autour de gp) pour que N64Recomp retrouve les tables de sauts
  .bios  services du BIOS (BIOS 0x8000..)  0x9FC08100..0x9FC0C000: le BIOS les copie en RAM 0x80004000 et le jeu les
         appelle par une table; le runtime redirige ces adresses vers 0x9FC08000 (stubs.cpp). Seules quelques
         fonctions sont recompilees (`only`): les autres, en assembleur a la main, sont remplacees dans kernel_fatfurwa.cpp.
"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.environ.get('BURIKI_WORK') or os.path.join(ROOT, 'work')


def p(*parts):
    return os.path.join(ROOT, *parts)


def w(name):
    return os.path.join(WORK, name)


SECTIONS = [
    dict(name='.text', image=w('fatfurwa_image_80008000.bin'), vram=0x80008000,
         funcs=p('tools', 'data', 'functions_text_fatfurwa.txt'), extra=None,
         lo=0x80008000, hi=0x80076898),
    dict(name='.bios', image=w('bios_9fc00000.bin'), vram=0x9FC00000,
         funcs=p('tools', 'data', 'functions_bios_fatfurwa.txt'), extra=None,
         lo=0x9FC08100, hi=0x9FC0C000,
         only={0x9FC08100, 0x9FC09300, 0x9FC09A3C, 0x9FC09B04, 0x9FC09B24, 0x9FC09C50}),
]

COMBINED_ROM = w('recomp_rom.bin')
